from urllib.parse import DefragResult

import pandas as pd

def extract(file_name):

    temp_df = pd.read_excel(file_name, header=None)

    # Case-insensitive header detection
    header_matches = temp_df.apply(
        lambda row: row.astype(str).str.contains("superset id", case=False).any(),
        axis=1
    )

    if not header_matches.any():
        raise ValueError("Could not find 'Superset Id' header.")

    header_row = header_matches.idxmax()

    df = temp_df.iloc[header_row + 1:].copy()

    # Clean column names
    df.columns = [
        str(col).strip() if pd.notna(col) else f"Column_{i}"
        for i, col in enumerate(temp_df.iloc[header_row])
    ]

    # Remove footer garbage (empty OR report rows)
    stop_rows = df[
        df.isna().all(axis=1) |
        df.astype(str).apply(
            lambda r: r.str.contains("report", case=False).any(),
            axis=1
        )
    ].index

    if len(stop_rows) > 0:
        df = df.loc[:stop_rows[0]-1]

    return df.reset_index(drop=True)


def drop_cols(df, cols):
    return df.drop(columns=cols)

def fill_missing_values(df):

    # Fill numeric columns with 0
    numeric_cols = df.select_dtypes(include='number').columns
    df[numeric_cols] = df[numeric_cols].fillna(0)

    # Fill object/text columns with NA
    object_cols = df.select_dtypes(include='object').columns
    df[object_cols] = df[object_cols].fillna("NA")

    return df