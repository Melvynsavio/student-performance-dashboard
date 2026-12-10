# Student Performance Dashboard

The Streamlit dashboard shows student statistics, four Matplotlib charts, a parental involvement comparison, and filtered CSV downloads. Use **Student records** to search, add, edit, and delete records using their generated Student IDs.

## Run locally

```sh
python -m pip install -r requirements.txt
python -m streamlit run dashboard.py
```

The app creates `student_performance.db` beside the source files on first launch and imports `StudentPerformanceFactors.csv`. The CSV has no age column, so imported ages start blank.

## Streamlit Community Cloud

Use `dashboard.py` as the main file. The hosted SQLite database is local to the app instance. If the host replaces its filesystem, the app recreates the database from the CSV and changes made through the GUI are lost.
