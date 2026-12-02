"""Lightweight data profiling and deterministic issue signals."""
import pandas as pd
def profile_dataframe(df: pd.DataFrame) -> dict:
    missing = {str(c):int(v) for c,v in df.isna().sum().items()}
    duplicates = int(df.duplicated().sum())
    numeric = df.select_dtypes(include="number")
    correlations = numeric.corr(numeric_only=True).round(3).fillna(0).to_dict() if len(numeric.columns)>1 else {}
    warnings=[]
    if duplicates: warnings.append(f"{duplicates} duplicate rows detected")
    for col,n in missing.items():
        if n: warnings.append(f"{col}: {n} missing values")
    return {"rows":len(df),"columns":len(df.columns),"missing":missing,
            "duplicate_rows":duplicates,"numeric_summary":numeric.describe().round(3).to_dict(),
            "correlations":correlations,"warnings":warnings}
