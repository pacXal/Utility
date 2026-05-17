import streamlit as st
import polars as pl

from utils.exporter import (
    create_zip,
    dataframe_to_csv_bytes
)

from utils.cleaner import (
    remove_blank_rows,
    trim_whitespace,
    remove_duplicate_rows,
    remove_duplicate_by_columns
)

from utils.helpers import (
    format_number,
    show_dataframe_preview,
    safe_progress
)


def merger_page():

    st.header("🔗 Merger & Cleaner")

    uploaded_files = st.file_uploader(
        "Upload CSV Files",
        type=["csv"],
        accept_multiple_files=True
    )

    if not uploaded_files:
        return

    st.success(
        f"{len(uploaded_files)} files uploaded"
    )

    st.subheader("⚙️ Processing Options")

    remove_blanks = st.checkbox(
        "Remove Blank Rows",
        value=True
    )

    trim_spaces = st.checkbox(
        "Trim Whitespaces",
        value=True
    )

    dedupe_mode = st.selectbox(
        "Deduplicate Mode",
        [
            "No Deduplication",
            "Full Row",
            "Selected Columns"
        ]
    )

    selected_columns = []

    preview_df = None

    try:

        preview_df = pl.read_csv(
            uploaded_files[0],
            infer_schema_length=1000
        )

        uploaded_files[0].seek(0)

    except Exception as e:

        st.error(
            f"Unable to preview columns: {e}"
        )

        return

    if dedupe_mode == "Selected Columns":

        selected_columns = st.multiselect(
            "Select Columns",
            preview_df.columns
        )

    st.divider()

    if st.button(
        "🚀 Process Files",
        use_container_width=True
    ):

        try:

            progress = st.progress(0)

            merged_df = None

            total_input_rows = 0

            for idx, file in enumerate(uploaded_files):

                df = pl.read_csv(
                    file,
                    ignore_errors=True,
                    infer_schema_length=10000
                )

                total_input_rows += len(df)

                if remove_blanks:
                    df = remove_blank_rows(df)

                if trim_spaces:
                    df = trim_whitespace(df)

                if merged_df is None:

                    merged_df = df

                else:

                    merged_df = pl.concat(
                        [merged_df, df],
                        how="diagonal"
                    )

                safe_progress(
                    progress,
                    idx + 1,
                    len(uploaded_files)
                )

            original_rows = len(merged_df)

            removed_duplicates = 0

            if dedupe_mode == "Full Row":

                merged_df = remove_duplicate_rows(
                    merged_df
                )

                removed_duplicates = (
                    original_rows - len(merged_df)
                )

            elif (
                dedupe_mode == "Selected Columns"
                and selected_columns
            ):

                merged_df = (
                    remove_duplicate_by_columns(
                        merged_df,
                        selected_columns
                    )
                )

                removed_duplicates = (
                    original_rows - len(merged_df)
                )

            st.subheader("📄 Preview")

            show_dataframe_preview(merged_df)

            summary_df = pl.DataFrame({
                "Metric": [
                    "Input Rows",
                    "Output Rows",
                    "Duplicates Removed"
                ],
                "Value": [
                    total_input_rows,
                    len(merged_df),
                    removed_duplicates
                ]
            })

            summary_csv = (
                summary_df.write_csv()
                .encode("utf-8")
            )

            merged_csv = dataframe_to_csv_bytes(
                merged_df
            )

            files = {
                "merged_output.csv": merged_csv,
                "summary_report.csv": summary_csv
            }

            zip_buffer = create_zip(files)

            st.success(
                f"""
                Processing Completed

                Final Rows:
                {format_number(len(merged_df))}

                Duplicates Removed:
                {format_number(removed_duplicates)}
                """
            )

            st.download_button(
                label="⬇️ Download ZIP",
                data=zip_buffer,
                file_name="merged_output.zip",
                mime="application/zip",
                use_container_width=True
            )

        except Exception as e:

            st.error(
                f"Processing failed: {e}"
            )