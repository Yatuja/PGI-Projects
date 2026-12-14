# resource_forecasting_app.py
# Resource Forecasting for Manufacturing: Streamlit prototype
# Run: python -m streamlit run resource_forecasting_app.py
#
# Everything runs from this one file. The data is realistic SAMPLE data for one
# fictional auto-parts plant, generated with a fixed seed, so results are the
# same every time. Nothing here is real company data.

import warnings
from datetime import timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.optimize import linprog
from sklearn.ensemble import GradientBoostingRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

warnings.filterwarnings("ignore")

st.set_page_config(page_title="Resource Forecasting for Manufacturing",
                   page_icon="🏭", layout="wide")

HORIZON = 12          # months to forecast
ALERT_DAYS = 28       # warn when stock covers fewer days than this
HOURS_PER_WORKER = 200  # regular hours per worker per month

# ---------------------------------------------------------------------------
# 1. SAMPLE DATA
# ---------------------------------------------------------------------------

@st.cache_data
def make_sample_data(seed: int = 42) -> pd.DataFrame:
    """Five years of monthly data for one plant (Dec 2021 to Nov 2026)."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2021-12-01", periods=60, freq="MS")
    t = np.arange(60)
    month = dates.month

    # Seasonality: year-end push in March, monsoon dip in Jun-Jul,
    # festival peak in Sep-Nov.
    season = {1: 0.00, 2: 0.02, 3: 0.06, 4: 0.00, 5: -0.02, 6: -0.08,
              7: -0.07, 8: 0.00, 9: 0.08, 10: 0.12, 11: 0.10, 12: -0.03}
    s = np.array([season[m] for m in month])

    production = 40000 * (1.06 ** (t / 12)) * (1 + s) * rng.normal(1, 0.03, 60)

    # Natural resources
    summer = np.isin(month, [4, 5, 6]).astype(float)
    steel_t = production * 0.012 * rng.normal(1, 0.025, 60)
    water_kl = production * 0.15 * (1 + 0.10 * summer) * rng.normal(1, 0.03, 60)
    power_mwh = production * 0.025 * (1 + 0.08 * summer) * rng.normal(1, 0.025, 60)

    # Imports: electronic sensors bought from abroad
    import_units = production * 0.60 * rng.normal(1, 0.04, 60)
    usd_inr = 73.5 + t * 0.24 + rng.normal(0, 0.5, 60)
    usd_price = 12 + t * 0.01 + rng.normal(0, 0.15, 60)
    crisis = ((dates >= "2021-12-01") & (dates <= "2022-06-01")).astype(float)
    freight_inr = 30 + 25 * crisis + rng.normal(0, 2, 60)       # per unit
    lead_days = 35 + 12 * crisis + rng.normal(0, 3, 60)
    duty = 0.10
    landed_cost_lakh = import_units * (usd_price * usd_inr * (1 + duty) + freight_inr) / 1e5

    # Exports: about a quarter of output, Western markets peak before Christmas
    west = np.isin(month, [9, 10, 11]).astype(float) * 0.06
    exports_total = production * 0.25 * (1 + west) * rng.normal(1, 0.04, 60)
    export_usa = exports_total * 0.45 * rng.normal(1, 0.03, 60)
    export_germany = exports_total * 0.35 * rng.normal(1, 0.03, 60)
    export_uae = exports_total - export_usa - export_germany

    # Workforce: output per worker improves about 2% a year
    productivity = 95 * (1.02 ** (t / 12)) * rng.normal(1, 0.015, 60)
    workers_needed = production / productivity
    headcount = np.round(workers_needed * rng.normal(0.97, 0.02, 60))
    overtime_hours = np.clip((workers_needed - headcount) * HOURS_PER_WORKER, 0, None)

    df = pd.DataFrame({
        "Month": dates,
        "Production (units)": production,
        "Steel (tonnes)": steel_t,
        "Water (kL)": water_kl,
        "Electricity (MWh)": power_mwh,
        "Imported sensors (units)": import_units,
        "USD/INR": usd_inr,
        "Sensor price (USD)": usd_price,
        "Freight per unit (₹)": freight_inr,
        "Supplier lead time (days)": lead_days,
        "Landed cost (₹ lakh)": landed_cost_lakh,
        "Exports total (units)": exports_total,
        "Exports USA (units)": export_usa,
        "Exports Germany (units)": export_germany,
        "Exports UAE (units)": export_uae,
        "Output per worker (units)": productivity,
        "Workers needed": workers_needed,
        "Headcount": headcount,
        "Overtime hours": overtime_hours,
    })
    return df.round(2)


# Position at the end of the history (Nov 2026). Sample figures.
CURRENT = {
    "steel_stock_t": 420,          # tonnes in the yard
    "sensor_stock_units": 30000,   # imported sensors in the warehouse
    "water_capacity_kl": 9200,     # monthly water supply contract
    "power_capacity_mwh": 1500,    # monthly sanctioned electricity load
}
COSTS = {
    "wage": 25000,          # ₹ per worker per month
    "overtime": 250,        # ₹ per overtime hour
    "hire": 30000,          # ₹ to recruit and train one worker
    "release": 50000,       # ₹ to release one worker
    "attrition": 0.015,     # share of workers who leave each month
    "max_ot_share": 0.15,   # overtime capped at 15% of regular hours
}
SKILL_SPLIT = {"Machine operators": 0.60, "Assemblers": 0.25,
               "Quality control": 0.10, "Maintenance": 0.05}
SHIFT_SPLIT = {"Shift A (6am-2pm)": 0.45, "Shift B (2pm-10pm)": 0.35,
               "Shift C (10pm-6am)": 0.20}
EXPORT_SPLIT = {"USA": 0.45, "Germany": 0.35, "UAE": 0.20}


# ---------------------------------------------------------------------------
# 2. FORECASTING: three models compared on the last 12 months
# ---------------------------------------------------------------------------

def mape(actual, pred):
    actual, pred = np.asarray(actual), np.asarray(pred)
    return float(np.mean(np.abs((actual - pred) / actual)) * 100)


def fit_sarima(y, steps):
    model = SARIMAX(y, order=(1, 1, 1), seasonal_order=(0, 1, 1, 12),
                    enforce_stationarity=False, enforce_invertibility=False)
    return model.fit(disp=False).forecast(steps)


def fit_holt_winters(y, steps):
    model = ExponentialSmoothing(y, trend="add", seasonal="mul",
                                 seasonal_periods=12)
    return model.fit().forecast(steps)


def fit_gradient_boosting(y, steps):
    """Gradient boosting on month, trend and the value 12 months earlier."""
    y = np.asarray(y, dtype=float)
    n = len(y)
    X = np.column_stack([np.arange(12, n), (np.arange(12, n) % 12), y[:-12]])
    model = GradientBoostingRegressor(n_estimators=300, max_depth=2,
                                      learning_rate=0.05, random_state=0)
    model.fit(X, y[12:])
    future_t = np.arange(n, n + steps)
    Xf = np.column_stack([future_t, future_t % 12, y[n - 12:n - 12 + steps]])
    # Trees can't extend a trend, so add the average yearly growth back in.
    growth = np.mean(y[-12:]) / np.mean(y[-24:-12])
    return model.predict(Xf) * np.sqrt(growth)


MODELS = {"SARIMA": fit_sarima, "Holt-Winters": fit_holt_winters,
          "Gradient boosting": fit_gradient_boosting}

FORECAST_SERIES = ["Production (units)", "Steel (tonnes)", "Water (kL)",
                   "Electricity (MWh)", "Imported sensors (units)",
                   "Exports total (units)"]


@st.cache_data
def run_forecasts(df: pd.DataFrame):
    """Test every model on the last 12 months, keep the best, refit on all data."""
    future = pd.date_range(df["Month"].iloc[-1] + pd.offsets.MonthBegin(1),
                           periods=HORIZON, freq="MS")
    scores, forecasts = [], pd.DataFrame({"Month": future})
    for col in FORECAST_SERIES:
        y = df[col].to_numpy(dtype=float)
        train, test = y[:-HORIZON], y[-HORIZON:]
        results = {}
        for name, fn in MODELS.items():
            try:
                results[name] = mape(test, fn(train, HORIZON))
            except Exception:
                results[name] = np.nan
        best = min((m for m in results if not np.isnan(results[m])),
                   key=lambda m: results[m])
        forecasts[col] = np.asarray(MODELS[best](y, HORIZON))
        scores.append({"Series": col, **{f"{m} MAPE (%)": round(v, 2)
                                          for m, v in results.items()},
                       "Chosen model": best})

    # Exchange rate and productivity: steady trends, so a straight line is enough
    for col in ["USD/INR", "Output per worker (units)", "Sensor price (USD)"]:
        y = df[col].to_numpy(dtype=float)
        slope, intercept = np.polyfit(np.arange(len(y)), y, 1)
        forecasts[col] = intercept + slope * np.arange(len(y), len(y) + HORIZON)
    forecasts["Freight per unit (₹)"] = df["Freight per unit (₹)"].tail(6).mean()
    forecasts["Supplier lead time (days)"] = df["Supplier lead time (days)"].tail(6).mean()
    return forecasts, pd.DataFrame(scores)


# ---------------------------------------------------------------------------
# 3. WHAT-IF SCENARIO, WORKFORCE OPTIMISER AND ALERTS
# ---------------------------------------------------------------------------

def apply_scenario(fc: pd.DataFrame, demand_pct, fx_pct, delay_weeks, prod_pct):
    out = fc.copy()
    demand = 1 + demand_pct / 100
    for col in FORECAST_SERIES:
        out[col] = out[col] * demand
    out["USD/INR"] = out["USD/INR"] * (1 + fx_pct / 100)
    out["Supplier lead time (days)"] = out["Supplier lead time (days)"] + 7 * delay_weeks
    out["Output per worker (units)"] = out["Output per worker (units)"] * (1 + prod_pct / 100)
    out["Landed cost (₹ lakh)"] = out["Imported sensors (units)"] * (
        out["Sensor price (USD)"] * out["USD/INR"] * 1.10 + out["Freight per unit (₹)"]) / 1e5
    for country, share in EXPORT_SPLIT.items():
        out[f"Exports {country} (units)"] = out["Exports total (units)"] * share
    out["Workers needed"] = out["Production (units)"] / out["Output per worker (units)"]
    return out


def plan_workforce(workers_needed, start_headcount):
    """Linear programme: cheapest mix of headcount, overtime, hiring and releases.

    Variables per month t: W (headcount), H (hires), R (releases), O (overtime hours).
    Solved with SciPy's HiGHS solver (no extra install needed).
    """
    n = len(workers_needed)
    c_, a = COSTS, COSTS["attrition"]
    # order: W0..Wn-1, H0.., R0.., O0..
    idx = lambda k, t: k * n + t
    nv = 4 * n
    cost = np.zeros(nv)
    for t in range(n):
        cost[idx(0, t)] = c_["wage"]
        cost[idx(1, t)] = c_["hire"]
        cost[idx(2, t)] = c_["release"]
        cost[idx(3, t)] = c_["overtime"]
    A_eq, b_eq, A_ub, b_ub = [], [], [], []
    for t in range(n):
        # W_t = (1-a) W_{t-1} + H_t - R_t
        row = np.zeros(nv)
        row[idx(0, t)] = 1
        row[idx(1, t)] = -1
        row[idx(2, t)] = 1
        if t == 0:
            b_eq.append((1 - a) * start_headcount)
        else:
            row[idx(0, t - 1)] = -(1 - a)
            b_eq.append(0)
        A_eq.append(row)
        # Hours: 200 W_t + O_t >= required hours
        row = np.zeros(nv)
        row[idx(0, t)] = -HOURS_PER_WORKER
        row[idx(3, t)] = -1
        A_ub.append(row)
        b_ub.append(-workers_needed[t] * HOURS_PER_WORKER)
        # Overtime cap: O_t <= 15% of regular hours
        row = np.zeros(nv)
        row[idx(3, t)] = 1
        row[idx(0, t)] = -c_["max_ot_share"] * HOURS_PER_WORKER
        A_ub.append(row)
        b_ub.append(0)
    res = linprog(cost, A_ub=np.array(A_ub), b_ub=b_ub, A_eq=np.array(A_eq),
                  b_eq=b_eq, bounds=[(0, None)] * nv, method="highs")
    if not res.success:
        return None
    x = res.x
    plan = pd.DataFrame({
        "Workers needed": np.round(workers_needed),
        "Planned headcount": np.round(x[0:n]),
        "Hires": np.round(x[n:2 * n]),
        "Releases": np.round(x[2 * n:3 * n]),
        "Overtime hours": np.round(x[3 * n:4 * n]),
    })
    plan["Monthly cost (₹ lakh)"] = (
        plan["Planned headcount"] * c_["wage"] + plan["Hires"] * c_["hire"]
        + plan["Releases"] * c_["release"] + plan["Overtime hours"] * c_["overtime"]) / 1e5
    return plan


def build_alerts(sc: pd.DataFrame, plan: pd.DataFrame):
    alerts = []
    first = sc["Month"].iloc[0]

    # Steel: days of stock left at next month's use
    steel_daily = sc["Steel (tonnes)"].iloc[0] / 30
    steel_days = CURRENT["steel_stock_t"] / steel_daily
    if steel_days < ALERT_DAYS:
        need = sc["Steel (tonnes)"].iloc[:2].sum() - CURRENT["steel_stock_t"]
        alerts.append(("High", "Natural resources", "Steel",
                       f"Only {steel_days:.0f} days of stock left. Order about "
                       f"{need:,.0f} tonnes to cover the next 2 months.",
                       first.strftime("%b %Y")))

    # Imported sensors: stock must outlast the supplier lead time plus 2 weeks
    lead = sc["Supplier lead time (days)"].iloc[0]
    sensor_daily = sc["Imported sensors (units)"].iloc[0] / 30
    sensor_days = CURRENT["sensor_stock_units"] / sensor_daily
    if sensor_days < lead + 14:
        alerts.append(("High", "Imports", "Imported sensors",
                       f"Stock covers {sensor_days:.0f} days but shipments take "
                       f"{lead:.0f} days. Place the next order now.",
                       first.strftime("%b %Y")))

    # Water and electricity: forecast above the contracted supply
    for col, cap_key, unit in [("Water (kL)", "water_capacity_kl", "kL"),
                               ("Electricity (MWh)", "power_capacity_mwh", "MWh")]:
        over = sc[sc[col] > CURRENT[cap_key]]
        if len(over):
            peak = over.loc[over[col].idxmax()]
            alerts.append(("Medium", "Natural resources", col.split(" (")[0],
                           f"Forecast exceeds the {CURRENT[cap_key]:,} {unit} supply "
                           f"in {len(over)} month(s), peaking at {peak[col]:,.0f} {unit}. "
                           "Arrange extra supply.",
                           peak["Month"].strftime("%b %Y")))

    # Workforce: hiring needed
    if plan is not None:
        hires = plan["Hires"].sum()
        if hires > 0:
            m = sc["Month"].iloc[int(plan["Hires"].to_numpy().nonzero()[0][0])]
            alerts.append(("Medium", "Workforce", "Workers",
                           f"Plan needs {hires:,.0f} new hires over the year, "
                           f"starting {m.strftime('%b %Y')}. Begin recruiting 4-6 weeks earlier.",
                           m.strftime("%b %Y")))
        peak_ot = plan["Overtime hours"].max()
        if peak_ot > 0:
            m = sc["Month"].iloc[int(plan["Overtime hours"].idxmax())]
            alerts.append(("Low", "Workforce", "Overtime",
                           f"Overtime peaks at {peak_ot:,.0f} hours in {m.strftime('%b %Y')}.",
                           m.strftime("%b %Y")))
    order = {"High": 0, "Medium": 1, "Low": 2}
    alerts.sort(key=lambda a: order[a[0]])
    return pd.DataFrame(alerts, columns=["Priority", "Area", "Resource", "Warning", "When"])


# ---------------------------------------------------------------------------
# 4. CHART HELPER
# ---------------------------------------------------------------------------

def history_forecast_chart(df, sc, col, title, capacity=None, unit=""):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["Month"], y=df[col], name="Actual",
                             line=dict(color="#2563EB")))
    fig.add_trace(go.Scatter(
        x=pd.concat([df["Month"].tail(1), sc["Month"]]),
        y=pd.concat([df[col].tail(1), sc[col]]),
        name="Forecast", line=dict(color="#F97316", dash="dash")))
    if capacity:
        fig.add_hline(y=capacity, line_dash="dot", line_color="#DC2626",
                      annotation_text=f"Supply limit: {capacity:,} {unit}")
    fig.update_layout(title=title, height=360, margin=dict(t=50, b=20, l=10, r=10),
                      legend=dict(orientation="h", y=1.02, x=1, xanchor="right"),
                      hovermode="x unified")
    return fig


# ---------------------------------------------------------------------------
# 5. APP
# ---------------------------------------------------------------------------

df = make_sample_data()
CURRENT["headcount"] = int(df["Headcount"].iloc[-1])  # workers on the rolls now
with st.spinner("Training and comparing forecasting models..."):
    base_fc, scores = run_forecasts(df)

with st.sidebar:
    st.title("🏭 Resource Forecasting")
    page = st.radio("Page", ["Overview", "Natural resources", "Imports and exports",
                             "Workforce", "Model report", "Data"])
    st.divider()
    st.subheader("What-if scenario")
    st.caption("Changes apply to every page.")
    demand_pct = st.slider("Change in customer demand (%)", -30, 30, 0)
    fx_pct = st.slider("Change in USD/INR rate (%)", -10, 15, 0)
    delay_weeks = st.slider("Port delay (weeks)", 0, 6, 0)
    prod_pct = st.slider("Change in worker productivity (%)", -15, 15, 0)
    st.divider()
    st.caption("Sample data for one fictional auto-parts plant, Dec 2021 to Nov 2026. "
               "Forecast: Dec 2026 to Nov 2027.")

sc = apply_scenario(base_fc, demand_pct, fx_pct, delay_weeks, prod_pct)
plan = plan_workforce(sc["Workers needed"].to_numpy(), CURRENT["headcount"])
alerts = build_alerts(sc, plan)
scenario_on = any([demand_pct, fx_pct, delay_weeks, prod_pct])

st.title("Resource Forecasting for Manufacturing")
if scenario_on:
    st.info(f"What-if scenario active: demand {demand_pct:+d}%, USD/INR {fx_pct:+d}%, "
            f"port delay {delay_weeks} week(s), productivity {prod_pct:+d}%.")

if page == "Overview":
    st.caption("Next 12 months at a glance, for natural resources, trade and the workforce.")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Production", f"{sc['Production (units)'].sum() / 1e5:,.1f} lakh units")
    c2.metric("Steel needed", f"{sc['Steel (tonnes)'].sum():,.0f} t")
    c3.metric("Electricity", f"{sc['Electricity (MWh)'].sum():,.0f} MWh")
    c4.metric("Import cost", f"₹{sc['Landed cost (₹ lakh)'].sum() / 100:,.1f} crore")
    c5.metric("Peak workers needed", f"{sc['Workers needed'].max():,.0f}")

    st.subheader("Early-warning alerts")
    if alerts.empty:
        st.success("No shortages expected in the next 12 months.")
    else:
        st.dataframe(alerts, hide_index=True)

    st.plotly_chart(history_forecast_chart(df, sc, "Production (units)",
                                           "Production drives every other forecast"))

elif page == "Natural resources":
    st.caption("Raw materials, water and energy, from the production forecast and past use.")
    steel_days = CURRENT["steel_stock_t"] / (sc["Steel (tonnes)"].iloc[0] / 30)
    c1, c2, c3 = st.columns(3)
    c1.metric("Steel in stock", f"{CURRENT['steel_stock_t']:,} t",
              f"{steel_days:.0f} days left", delta_color="off")
    c2.metric("Water, next 12 months", f"{sc['Water (kL)'].sum():,.0f} kL")
    c3.metric("Electricity, next 12 months", f"{sc['Electricity (MWh)'].sum():,.0f} MWh")
    st.plotly_chart(history_forecast_chart(df, sc, "Steel (tonnes)", "Steel (tonnes per month)"))
    left, right = st.columns(2)
    left.plotly_chart(history_forecast_chart(df, sc, "Water (kL)", "Water (kL per month)",
                                             CURRENT["water_capacity_kl"], "kL"))
    right.plotly_chart(history_forecast_chart(df, sc, "Electricity (MWh)",
                                              "Electricity (MWh per month)",
                                              CURRENT["power_capacity_mwh"], "MWh"))
    table = sc[["Month", "Steel (tonnes)", "Water (kL)", "Electricity (MWh)"]].copy()
    table["Month"] = table["Month"].dt.strftime("%b %Y")
    st.dataframe(table.round(0), hide_index=True)

elif page == "Imports and exports":
    st.caption("Imported sensors, their landed cost in rupees, and export orders by country.")
    last12 = df["Landed cost (₹ lakh)"].tail(12).sum()
    next12 = sc["Landed cost (₹ lakh)"].sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Sensors to import", f"{sc['Imported sensors (units)'].sum() / 1e5:,.2f} lakh")
    c2.metric("Landed cost", f"₹{next12 / 100:,.1f} crore",
              f"{(next12 / last12 - 1) * 100:+.1f}% vs last 12 months", delta_color="inverse")
    c3.metric("Supplier lead time", f"{sc['Supplier lead time (days)'].iloc[0]:.0f} days")
    c4.metric("Exports", f"{sc['Exports total (units)'].sum() / 1e5:,.2f} lakh units")
    left, right = st.columns(2)
    left.plotly_chart(history_forecast_chart(df, sc, "Imported sensors (units)",
                                             "Imported sensors (units per month)"))
    right.plotly_chart(history_forecast_chart(df, sc, "Landed cost (₹ lakh)",
                                              "Landed cost (₹ lakh per month)"))
    fig = go.Figure()
    for country in EXPORT_SPLIT:
        fig.add_trace(go.Bar(x=sc["Month"], y=sc[f"Exports {country} (units)"], name=country))
    fig.update_layout(barmode="stack", title="Export forecast by country (units)", height=360,
                      margin=dict(t=50, b=20, l=10, r=10))
    st.plotly_chart(fig)
    st.plotly_chart(history_forecast_chart(df, sc, "USD/INR", "USD/INR exchange rate"))

elif page == "Workforce":
    st.caption("Workers needed from the production forecast, and the cheapest plan to meet it "
               "(linear optimisation of headcount, overtime, hiring and releases).")
    if plan is None:
        st.error("No workable plan found for this scenario.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Current headcount", f"{CURRENT['headcount']:,}")
        c2.metric("Peak workers needed", f"{plan['Workers needed'].max():,.0f}")
        c3.metric("Hires over 12 months", f"{plan['Hires'].sum():,.0f}")
        c4.metric("Workforce cost", f"₹{plan['Monthly cost (₹ lakh)'].sum() / 100:,.2f} crore")
        fig = go.Figure()
        fig.add_trace(go.Bar(x=sc["Month"], y=plan["Planned headcount"], name="Planned headcount",
                             marker_color="#2563EB"))
        fig.add_trace(go.Scatter(x=sc["Month"], y=plan["Workers needed"], name="Workers needed",
                                 line=dict(color="#F97316", width=3)))
        fig.update_layout(title="Planned headcount vs workers needed", height=380,
                          margin=dict(t=50, b=20, l=10, r=10))
        st.plotly_chart(fig)
        table = plan.copy()
        table.insert(0, "Month", sc["Month"].dt.strftime("%b %Y"))
        st.dataframe(table.round(1), hide_index=True)

        st.subheader("Average workers needed per month, by skill and shift")
        avg = plan["Workers needed"].mean()
        left, right = st.columns(2)
        left.dataframe(pd.DataFrame({"Skill": list(SKILL_SPLIT),
                                     "Workers": [round(avg * s) for s in SKILL_SPLIT.values()]}),
                       hide_index=True)
        right.dataframe(pd.DataFrame({"Shift": list(SHIFT_SPLIT),
                                      "Workers": [round(avg * s) for s in SHIFT_SPLIT.values()]}),
                        hide_index=True)

elif page == "Model report":
    st.caption("Each model was trained on the first 48 months and tested on the last 12 it had "
               "not seen. The one with the lowest MAPE (average % error) is used for the forecast.")
    st.dataframe(scores, hide_index=True)
    st.markdown(
        "- **SARIMA**: a seasonal time-series model (statsmodels).\n"
        "- **Holt-Winters**: exponential smoothing with trend and seasonality.\n"
        "- **Gradient boosting**: a tree model using month, trend and last year's value "
        "(scikit-learn; plays the role of XGBoost without the extra install).\n"
        "- Exchange rate, sensor price and output per worker follow a straight-line trend.\n"
        "- The workforce plan is a linear programme solved with SciPy's HiGHS solver.")

elif page == "Data":
    st.caption("The sample history behind every forecast. Download it for Power BI.")
    view = df.copy()
    view["Month"] = view["Month"].dt.strftime("%b %Y")
    st.dataframe(view, hide_index=True)
    st.download_button("Download history (CSV)", df.to_csv(index=False).encode("utf-8"),
                       "resource_history.csv", "text/csv")
    fc_out = sc.copy()
    fc_out["Month"] = fc_out["Month"].dt.strftime("%Y-%m")
    st.download_button("Download forecast (CSV)", fc_out.round(2).to_csv(index=False).encode("utf-8"),
                       "resource_forecast.csv", "text/csv")
