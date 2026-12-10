import pandas as pd
import streamlit as st

PERFORMANCE_ORDER = ["Needs Improvement", "Good", "Excellent"]


def performance_categories(scores):
    return pd.cut(
        scores, bins=[float("-inf"), 60, 80, float("inf")],
        labels=PERFORMANCE_ORDER, right=False,
    )


def show_analysis(records):
    st.subheader("Student record preview")
    st.dataframe(records.head(10), hide_index=True)

    cleaned = records.copy()
    for field in ("Exam_Score", "Hours_Studied"):
        cleaned[field] = pd.to_numeric(cleaned[field], errors="coerce")
    for field in cleaned.columns.difference(["Student_ID", "Age"]):
        column = cleaned[field]
        if column.isna().any() and column.notna().any():
            fill = column.median() if pd.api.types.is_numeric_dtype(column) else column.mode().iloc[0]
            cleaned[field] = column.fillna(fill)

    st.subheader("Dataset information")
    st.caption("Missing values are filled in the analysis copy where possible. Unknown ages stay blank.")
    st.dataframe(pd.DataFrame({
        "Data type": records.dtypes.astype(str),
        "Non-null records": records.count(),
        "Missing before": records.isna().sum(),
        "Missing after": cleaned.isna().sum(),
    }))

    scores = cleaned["Exam_Score"]
    hours = cleaned["Hours_Studied"]
    first, second, third = st.columns(3)
    first.metric("Mean exam score", f"{scores.mean():.2f}")
    second.metric("Median exam score", f"{scores.median():.2f}")
    third.metric("Population standard deviation", f"{scores.std(ddof=0):.2f}")
    first, second, third = st.columns(3)
    first.metric("Minimum study hours", f"{hours.min():g}")
    second.metric("Maximum study hours", f"{hours.max():g}")
    third.metric("Students scoring above 80", int(scores.gt(80).sum()))

    cleaned["Study_Efficiency"] = scores.div(hours.where(hours.ne(0)))
    cleaned["Performance_Category"] = performance_categories(scores)
    st.subheader("Calculated student records")
    st.caption("Study efficiency is exam score divided by study hours. It is blank when study hours are zero.")
    st.dataframe(cleaned.head(10), hide_index=True)

