import streamlit as st

from utils.constants import (
    SUPPORTED_EXTENSIONS,
    MAX_EXCEL_ROWS_WARNING
)


def validate_file_extension(filename):
    """
    Validate supported file extensions.
    """

    extension = (
        filename.split(".")[-1]
        .lower()
    )

    return extension in SUPPORTED_EXTENSIONS


def validate_row_integrity(
    input_rows,
    output_rows,
    removed_rows
):
    """
    Validate row counts.
    """

    expected = (
        output_rows + removed_rows
    )

    if input_rows != expected:

        st.error(
            f"""
            Validation Failed

            Input Rows:
            {input_rows:,}

            Output + Removed:
            {expected:,}
            """
        )

        return False

    return True


def warn_large_excel_file(
    total_rows
):
    """
    Warn for very large Excel files.
    """

    if (
        total_rows >
        MAX_EXCEL_ROWS_WARNING
    ):

        st.warning(
            f"""
            Large Excel file detected:
            {total_rows:,} rows

            CSV format is strongly recommended
            for better performance.
            """
        )


def validate_selected_columns(
    selected_columns
):
    """
    Ensure at least one column selected.
    """

    if not selected_columns:

        st.warning(
            "Please select at least one column."
        )

        return False

    return True