import pandas as pd

df = pd.read_csv("resume_data.csv")

print(df[[
    "skills",
    "skills_required",
    "matched_score"
]].head())