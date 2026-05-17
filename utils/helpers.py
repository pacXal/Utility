import os
import tempfile
import streamlit as st


def ensure_directory(path):
    """
    Create directory if not exists.
    """

    os.makedirs(path, exist_ok=True)


def get_temp_file_path(
    prefix="temp_",
    suffix=".csv"
):
    """
    Generate temporary file path.
    """

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        prefix=prefix,
        suffix=suffix
    )

    temp_file.close()

    return temp_file.name


def format_number(value):
    """
    Format numbers with commas.
    """

    return f"{value:,}"


def safe_progress(progress_bar, current, total):
    """
    Update Streamlit progress safely.
    """

    if total <= 0:
        progress_bar.progress(0)

    else:
        progress_bar.progress(
            min(current / total, 1.0)
        )


def show_dataframe_preview(
    df,
    rows=10
):
    """
    Show preview safely.
    """

    try:

        st.dataframe(
            df.head(rows),
            use_container_width=True
        )

    except Exception as e:

        st.warning(
            f"Preview unavailable: {e}"
        )


def estimate_memory_usage(
    rows,
    columns,
    avg_bytes_per_cell=20
):
    """
    Rough RAM estimate.
    """

    estimated_bytes = (
        rows *
        columns *
        avg_bytes_per_cell
    )

    estimated_mb = (
        estimated_bytes / (1024 * 1024)
    )

    return round(estimated_mb, 2)