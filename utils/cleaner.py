import polars as pl


def remove_blank_rows(df):
    """
    Remove only fully blank rows.
    Safer than drop_nulls().
    """

    return df.filter(
        ~pl.all_horizontal(
            pl.all().is_null()
        )
    )


def trim_whitespace(df):
    """
    Trim spaces from string columns.
    """

    for col in df.columns:

        if df[col].dtype == pl.Utf8:

            df = df.with_columns(
                pl.col(col)
                .str.strip_chars()
                .alias(col)
            )

    return df


def lowercase_columns(df, columns):
    """
    Convert selected columns to lowercase.
    """

    for col in columns:

        if col in df.columns:

            df = df.with_columns(
                pl.col(col)
                .cast(pl.Utf8)
                .str.to_lowercase()
                .alias(col)
            )

    return df


def uppercase_columns(df, columns):
    """
    Convert selected columns to uppercase.
    """

    for col in columns:

        if col in df.columns:

            df = df.with_columns(
                pl.col(col)
                .cast(pl.Utf8)
                .str.to_uppercase()
                .alias(col)
            )

    return df


def remove_duplicate_rows(df):
    """
    Remove full duplicate rows.
    """

    return df.unique()


def remove_duplicate_by_columns(df, columns):
    """
    Remove duplicates using selected columns.
    """

    valid_columns = [
        col for col in columns
        if col in df.columns
    ]

    if not valid_columns:
        return df

    return df.unique(
        subset=valid_columns,
        keep="first"
    )


def remove_empty_columns(df):
    """
    Remove columns where all values are null.
    """

    keep_columns = []

    for col in df.columns:

        null_count = (
            df[col]
            .is_null()
            .sum()
        )

        if null_count != len(df):
            keep_columns.append(col)

    return df.select(keep_columns)