import numpy as np
import pandas as pd
df = pd.read_csv(r"S:\CHRIST\PP\ETE\StudentPerformanceFactors.csv")
print("10 student records:")
print(df.head(10))
print("\nDataset information:")
df.info()
print("\nMissing values before handling:")
print(df.isnull().sum())
for column in df.columns:
    if df[column].isnull().any():
        if pd.api.types.is_numeric_dtype(df[column]):
            df[column] = df[column].fillna(df[column].median())
        else:
            modes = df[column].mode()
            if not modes.empty:
                df[column] = df[column].fillna(modes.iloc[0])
print("\nMissing values after handling:")
print(df.isnull().sum())
df["Exam_Score"] = pd.to_numeric(df["Exam_Score"], errors="coerce")
df["Hours_Studied"] = pd.to_numeric(df["Hours_Studied"], errors="coerce")
df["Exam_Score"] = df["Exam_Score"].fillna(df["Exam_Score"].median())
df["Hours_Studied"] = df["Hours_Studied"].fillna(df["Hours_Studied"].median())
exam_scores = df["Exam_Score"].to_numpy()
study_hours = df["Hours_Studied"].to_numpy()
print("\nExam score statistics:")
print("Mean:", np.mean(exam_scores))
print("Median:", np.median(exam_scores))
print("Standard deviation:", np.std(exam_scores))  # Population standard deviation
print("\nHours studied:")
print("Minimum:", np.min(study_hours))
print("Maximum:", np.max(study_hours))
print("\nStudents scoring above 80:", np.sum(exam_scores > 80))
df["Study_Efficiency"] = np.divide(
    exam_scores,
    study_hours,
    out=np.full(len(df), np.nan, dtype=float),
    where=study_hours != 0
)
df["Performance_Category"] = np.select(
    [
        exam_scores >= 80,
        (exam_scores >= 60) & (exam_scores < 80),
        exam_scores < 60,
    ],
    ["Excellent", "Good", "Needs Improvement"],
    default="Needs Improvement",
)
print("\nUpdated dataset:")
print(df.head(10))