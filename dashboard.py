import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import student_database as database
from ETEnum_pan import PERFORMANCE_ORDER, performance_categories, show_analysis

FILTERS = {
    "Gender": "Gender",
    "Parental_Involvement": "Parental involvement",
    "Access_to_Resources": "Access to resources",
    "Motivation_Level": "Motivation level",
}
LEVEL_ORDER = ["Low", "Medium", "High"]


def show_chart(figure):
    figure.tight_layout()
    st.pyplot(figure)
    plt.close(figure)


def student_form(student=None):
    editing = student is not None
    form_key = f"edit_{student['Student_ID']}" if editing else "add_student"
    required = {"Gender", "Hours_Studied", "Attendance", "Exam_Score"}
    values = {}
    with st.form(form_key, clear_on_submit=not editing):
        core_columns = st.columns(3)
        for index, (field, sql_type) in enumerate(database.FIELDS.items()):
            label = field.replace("_", " ")
            current = student[field] if editing else None
            container = core_columns[index % 3] if index < 5 else st
            if sql_type.startswith("INTEGER"):
                default = 0 if field in required else None
                values[field] = container.number_input(
                    label, min_value=0, max_value=100 if field == "Attendance" else None,
                    step=1, value=current if editing else default, key=f"{form_key}_{field}",
                )
            elif field in FILTERS and field != "Gender":
                levels = LEVEL_ORDER if current in (*LEVEL_ORDER, None) else [*LEVEL_ORDER, current]
                values[field] = container.selectbox(
                    label, levels, index=levels.index(current) if current is not None else None,
                    key=f"{form_key}_{field}",
                )
            else:
                values[field] = container.text_input(label, value=current or "", key=f"{form_key}_{field}").strip() or None
        submitted = st.form_submit_button("Save changes" if editing else "Add student")
    if submitted and any(values[field] is None for field in required):
        st.error("Enter gender, hours studied, attendance, and exam score.")
        return None
    return values if submitted else None


def manage_students():
    if message := st.session_state.pop("student_message", None):
        st.success(message)
    operation = st.radio("Action", ["Search", "Add", "Update", "Delete"], horizontal=True)
    if operation == "Add":
        if (values := student_form()) is not None:
            student_id = database.add_student(values)
            st.session_state.student_message = f"Added student {student_id}."
            st.rerun()
    else:
        student_id = st.number_input("Student ID", min_value=1, value=None, step=1)
        if student_id is not None:
            student = database.find_student(student_id)
            if student is None:
                st.info(f"No student found with ID {student_id}.")
            elif operation == "Update":
                if (values := student_form(student)) is not None:
                    updated = database.update_student(student_id, values)
                    st.session_state.student_message = (
                        f"Updated student {student_id}." if updated else f"Student {student_id} is no longer available."
                    )
                    st.rerun()
            else:
                st.dataframe([dict(student)], hide_index=True)
                if operation == "Delete" and st.button(f"Delete student {student_id}", type="primary"):
                    deleted = database.delete_student(student_id)
                    st.session_state.student_message = (
                        f"Deleted student {student_id}." if deleted else f"Student {student_id} is no longer available."
                    )
                    st.rerun()
    st.subheader("All student records")
    st.dataframe(database.read_students(), hide_index=True)


st.set_page_config(page_title="Student Performance", layout="wide")
database.initialize_database()
page = st.sidebar.radio("Page", ["Dashboard", "Student records", "Numerical analysis"])
if page == "Student records":
    st.title("Student records")
    manage_students()
    st.stop()

st.title("Student Performance Dashboard" if page == "Dashboard" else "Student Performance Analysis")
records = database.read_students()

st.sidebar.header("Filter student records")
filtered = records
for field, label in FILTERS.items():
    options = sorted(records[field].dropna().unique())
    if field != "Gender":
        options = [level for level in LEVEL_ORDER if level in options] + [
            option for option in options if option not in LEVEL_ORDER
        ]
    selection = st.sidebar.multiselect(label, options, placeholder="All")
    if selection:
        filtered = filtered.loc[filtered[field].isin(selection)]

st.subheader("Overview")
st.caption(f"Showing {len(filtered):,} of {len(records):,} students")
if filtered.empty:
    st.info("No students match these filters. Clear or change a filter to see results.")
    st.stop()

if page == "Numerical analysis":
    show_analysis(filtered)
    st.stop()

score, attendance, study_hours = st.columns(3)
score.metric("Average exam score", f"{filtered['Exam_Score'].mean():.2f}")
attendance.metric("Average attendance", f"{filtered['Attendance'].mean():.2f}%")
study_hours.metric("Average study hours", f"{filtered['Hours_Studied'].mean():.2f}")

left, right = st.columns(2)
with left:
    st.subheader("Average exam score by gender")
    by_gender = filtered.groupby("Gender")["Exam_Score"].mean()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    bars = ax.bar(by_gender.index, by_gender, color="#336B87")
    ax.bar_label(bars, fmt="%.2f", padding=3)
    ax.set_ylim(0, max(100, by_gender.max() * 1.12))
    ax.set(xlabel="Gender", ylabel="Average exam score")
    show_chart(fig)

with right:
    st.subheader("Performance categories")
    categories = performance_categories(filtered["Exam_Score"]).value_counts(sort=False)
    categories = categories[categories.gt(0)]
    palette = dict(zip(PERFORMANCE_ORDER, ["#E6A04B", "#336B87", "#44876A"]))
    fig, ax = plt.subplots(figsize=(6, 3.5))
    wedges, _, _ = ax.pie(
        categories, colors=categories.index.map(palette), autopct="%1.1f%%"
    )
    ax.legend(
        wedges,
        [f"{name} ({count:,})" for name, count in categories.items()],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.13),
        frameon=False,
    )
    show_chart(fig)
    st.caption("Needs Improvement: below 60 · Good: 60 to below 80 · Excellent: 80 and above")

left, right = st.columns(2)
with left:
    st.subheader("Exam score distribution")
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.hist(filtered["Exam_Score"], bins=20, color="#336B87", edgecolor="white")
    ax.set(xlabel="Exam score", ylabel="Students")
    show_chart(fig)

with right:
    st.subheader("Study hours and exam scores")
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.scatter(filtered["Hours_Studied"], filtered["Exam_Score"], s=18, alpha=0.25, color="#336B87")
    ax.set(xlabel="Hours studied", ylabel="Exam score")
    show_chart(fig)

st.subheader("Exam scores by parental involvement")
summary = filtered.groupby("Parental_Involvement")["Exam_Score"].agg(["mean", "size"])
summary = summary.reindex(
    [level for level in LEVEL_ORDER if level in summary.index]
    + [level for level in summary.index if level not in LEVEL_ORDER]
)
summary = summary.rename(columns={"mean": "Average exam score", "size": "Students"})
summary.index.name = "Parental involvement"
st.dataframe(summary.round(2).reset_index(), hide_index=True)

st.download_button(
    "Download filtered records (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_student_records.csv",
    mime="text/csv",
)
