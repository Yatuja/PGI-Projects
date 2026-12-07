Student Attendance & Performance Dashboard

An interactive Streamlit dashboard showing attendance and academic performance for a synthetic group of 500 students.

Features
Overview cards: total students, attendees, absentees, passed, failed and average mark
Filters: department, academic year, result and today's attendance
Charts: attendance and pass/fail distribution, passed vs failed by department, average mark by department, average mark by subject, and attendance rate vs average mark
Student table: subject marks, average, result and the reason for each result, with a CSV download of the filtered records
Run it
bash
pip install -r requirements.txt
python -m streamlit run "student dashboard.py"

The app opens at http://localhost:8501. The dataset is built into the script, so no upload or extra file is needed.

Data and assumptions
The data comes from student_performance_dashboard.xlsx and is synthetic: it was generated for demonstration and doesn't describe real students.
A student passes if their average mark is 50 or more.
Subject-level marks are available for 5 sample students only, so the subject chart uses those students.
The attendance vs marks chart shows an association, not proof that attendance caused a result.
Built with

Python, Streamlit, pandas and Plotly.
