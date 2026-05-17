import polars as pl
import pandas as pd
import chardet
import os

from utils.constants import (
    DEFAULT_ENCODING,
    FALLBACK_ENCODING
)


def detect_encoding(uploaded_file):
    """
    Detect CSV encoding safely.
    """

    raw_data = uploaded_file.read(100000)

    uploaded_file.seek(0)

    result = chardet.detect(raw_data)

    encoding = result.get("encoding")

    if not encoding:
        encoding = DEFAULT_ENCODING

    return encoding


def read_csv_file(uploaded_file):
    """
    Read CSV using Polars.
    """

    encoding = detect_encoding(uploaded_file)

    try:

        df = pl.read_csv(
            uploaded_file,
            encoding=encoding,
            ignore_errors=True,
            infer_schema_length=10000
        )

    except Exception:

        uploaded_file.seek(0)

        df = pl.read_csv(
            uploaded_file,
            encoding=FALLBACK_ENCODING,
            ignore_errors=True,
            infer_schema_length=10000
        )

    return df


def read_excel(uploaded_file):
    """
    Read Excel using pandas.
    """

    return pd.read_excel(
        uploaded_file,
        engine="openpyxl"
    )


def get_extension(filename):
    """
    Return lowercase extension.
    """

    return os.path.splitext(
        filename
    )[1].lower()