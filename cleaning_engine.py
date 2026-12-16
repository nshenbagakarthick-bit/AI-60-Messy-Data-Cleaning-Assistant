import pandas as pd

REQUIRED_COLUMNS = [
    "record_id",
    "full_name",
    "phone",
    "email",
    "city",
    "signup_date"
]

CITY_MAP = {
    "chenai": "Chennai",
    "chennai": "Chennai",
    "madras": "Chennai",
    "banglore": "Bengaluru",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad"
}


# 1. Validate uploaded CSV
def validate_csv(df):

    if df.empty:
        raise ValueError("CSV file is empty.")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    return True


# 2. Profile dataset
def profile_data(df):

    rows = []

    for col in df.columns:

        s = df[col]

        rows.append({
            "column": col,
            "missing_values": int(s.isna().sum()),
            "duplicate_values": int(s.duplicated().sum()),
            "unique_values": int(s.nunique(dropna=True)),
            "data_type": str(s.dtype)
        })

    return pd.DataFrame(rows)


# 3. Calculate quality score
def quality_score(df):

    if df.empty or len(df.columns) == 0:
        return 0.0

    total = df.size

    missing = int(df.isna().sum().sum())

    duplicates = int(df.duplicated().sum())

    penalty = (missing + duplicates) / max(total, 1)

    score = 100.0 * (1.0 - penalty)

    return round(max(0.0, min(100.0, score)), 2)


# 4. Apply approved cleaning rule
def apply_rule(df, column, rule):

    result = df.copy()

    rows_before = len(result)

    if rule == "drop_duplicates":

        result = result.drop_duplicates()

        changed = rows_before - len(result)

        column = "Dataset"

    else:

        if column not in result.columns:
            raise ValueError(
                f"Column not found: {column}"
            )

        s = result[column].astype("string")

        old = s.copy()

        if rule == "trim_title":

            result[column] = (
                s.str.strip()
                .str.replace(r"\s+", " ", regex=True)
                .str.title()
            )

        elif rule == "trim_whitespace":

            result[column] = (
                s.str.strip()
                .str.replace(r"\s+", " ", regex=True)
            )

        elif rule == "normalize_phone":

            result[column] = s.str.replace(
                r"\D", "", regex=True
            )

        elif rule == "normalize_email":

            result[column] = (
                s.str.strip().str.lower()
            )

        elif rule == "standardize_city":

            result[column] = (
                s.str.strip()
                .str.lower()
                .map(CITY_MAP)
                .fillna(s.str.strip().str.title())
            )

        elif rule == "normalize_date":

            parsed = pd.to_datetime(
                s,
                errors="coerce",
                dayfirst=True,
                format="mixed"
            )

            result[column] = (
                parsed.dt.strftime("%Y-%m-%d")
                .where(parsed.notna(), s)
            )

        else:

            raise ValueError(
                f"Unsupported cleaning rule: {rule}"
            )

        changed = int(
            (old.fillna("") !=
             result[column].astype("string").fillna(""))
            .sum()
        )

    # 5. Create cleaning log
    log = {
        "column": column,
        "rule": rule,
        "changed_values": changed,
        "rows_before": rows_before,
        "rows_after": len(result),
        "status": "Applied"
    }

    return result, log


# 6. Generate cleaning log
def make_cleaning_log(logs):

    if not logs:
        return pd.DataFrame(columns=[
            "column",
            "rule",
            "changed_values",
            "rows_before",
            "rows_after",
            "status"
        ])

    return pd.DataFrame(logs)