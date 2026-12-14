# Resource Forecasting for Manufacturing

A Streamlit prototype that forecasts what a manufacturing plant will need over the next 12 months, across three resource areas:

- **Natural resources:** steel, water and electricity
- **Imports and exports:** imported sensors, their landed cost in rupees, supplier lead times and export orders by country
- **Human resources:** workers needed each month, and the cheapest plan of headcount, overtime, hiring and releases

It runs on realistic **sample data** for one fictional auto-parts plant (Dec 2021 to Nov 2026), built into the app. No real company data is used.

## Run it

```bash
pip install -r requirements.txt
python -m streamlit run resource_forecasting_app.py
```

The first load takes a few seconds while the models train.

## Pages

| Page | Shows |
|---|---|
| Overview | 12-month totals and the early-warning alerts, ranked by priority |
| Natural resources | Steel, water and electricity forecasts, days of steel stock left and supply limits |
| Imports and exports | Imported sensors, landed cost, exchange rate and exports by country |
| Workforce | Planned headcount vs workers needed, monthly hires, overtime and cost, and splits by skill and shift |
| Model report | Each model's error on the last 12 months and which one was chosen |
| Data | The sample history, with CSV downloads for Power BI |

The **What-if scenario** sliders in the sidebar change demand, the USD/INR rate, port delays and worker productivity. Every page and alert updates.

## How it works

1. **Sample data:** monthly production with growth and seasonality (March year-end push, monsoon dip, festival peak). Resources, imports, exports and workers are worked out from production, with random noise.
2. **Forecasting:** SARIMA, Holt-Winters and gradient boosting are trained on the first 48 months and tested on the last 12. The model with the lowest MAPE is refitted on all the data to forecast the next 12 months.
3. **Workforce plan:** a linear programme (SciPy's HiGHS solver) finds the lowest-cost mix of headcount, overtime (capped at 15% of regular hours), hiring and releases, allowing for 1.5% monthly attrition.
4. **Alerts:** flags steel stock under 28 days, imported stock that won't last the shipping time, months over the water or power supply limit, and hiring and overtime peaks.

## Notes

- Gradient boosting (scikit-learn) stands in for XGBoost, and SciPy's solver for PuLP. Both give the same kind of result without an extra install, and PuLP 4.x no longer bundles a solver.
- Stock levels, supply limits and costs are sample values set near the top of the file, in `CURRENT` and `COSTS`.
