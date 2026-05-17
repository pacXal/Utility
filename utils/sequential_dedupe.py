import streamlit as st
import polars as pl

from utils.exporter import (
    create_zip,
    dataframe_to_csv_bytes
)

from utils.hashing import (
    create_row_hash,
    create_column_hash
)

from utils.helpers import (
    safe_progress,
    format_number
)


def sequential_dedupe_page():

    st.header("🧠 Sequential Deduplicator")

    st.info(
        """
        Bottom-most file gets highest priority.

        Example:
        File C overrides File B and File A.
        """
    )

    uploaded_files = st.file_uploader(
        "Upload CSV Files",
        type=["csv"],
        accept_multiple_files=True
    )

    if not uploaded_files:
        return

    st.subheader("📂 Uploaded Files")

    for idx, file in enumerate(uploaded_files):

        st.write(
            f"Priority {idx + 1}: {file.name}"
        )

    dedupe_mode = st.selectbox(
        "Deduplicate By",
        [
            "Full Row",
            "Selected Columns"
        ]
    )

    selected_columns = []

    try:

        preview_df = pl.read_csv(
            uploaded_files[0],
            infer_schema_length=1000
        )

        uploaded_files[0].seek(0)

    except Exception as e:

        st.error(
            f"Unable to read columns: {e}"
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

            seen_hashes = set()

            processed_files = {}

            summary_rows = []

            reversed_files = list(
                reversed(uploaded_files)
            )

            progress = st.progress(0)

            for file_index, file in enumerate(
                reversed_files
            ):

                df = pl.read_csv(
                    file,
                    ignore_errors=True,
                    infer_schema_length=10000
                )

                original_rows = len(df)

                cleaned_rows = []

                removed_rows = 0

                for row in df.iter_rows(
                    named=True
                ):

                    if (
                        dedupe_mode
                        == "Selected Columns"
                    ):

                        row_hash = (
                            create_column_hash(
                                row,
                                selected_columns
                            )
                        )

                    else:

                        row_hash = (
                            create_row_hash(
                                row.values()
                            )
                        )

                    if row_hash not in seen_hashes:

                        seen_hashes.add(row_hash)

                        cleaned_rows.append(row)

                    else:

                        removed_rows += 1

                if cleaned_rows:

                    cleaned_df = pl.DataFrame(
                        cleaned_rows
                    )

                else:

                    # cleaned_df = pl.DataFrame()
                    cleaned_df = pl.DataFrame(
                            schema=df.schema
                        )

                processed_files[
                    f"cleaned_{file.name}"
                ] = dataframe_to_csv_bytes(
                    cleaned_df
                )

                summary_rows.append({
                    "file_name": file.name,
                    "original_rows": original_rows,
                    "removed_duplicates": removed_rows,
                    "final_rows": len(cleaned_df)
                })

                safe_progress(
                    progress,
                    file_index + 1,
                    len(reversed_files)
                )

            summary_df = pl.DataFrame(
                summary_rows
            )

            processed_files[
                "summary_report.csv"
            ] = (
                summary_df.write_csv()
                .encode("utf-8")
            )

            zip_buffer = create_zip(
                processed_files
            )

            st.success(
                """
                Sequential deduplication completed
                successfully.
                """
            )

            st.subheader("📊 Summary")

            st.dataframe(
                summary_df,
                use_container_width=True
            )

            total_removed = (
                summary_df[
                    "removed_duplicates"
                ].sum()
            )

            st.info(
                f"""
                Total Duplicates Removed:
                {format_number(total_removed)}
                """
            )

            st.download_button(
                label="⬇️ Download ZIP",
                data=zip_buffer,
                file_name=(
                    "sequential_deduplicated.zip"
                ),
                mime="application/zip",
                use_container_width=True
            )

        except Exception as e:

            st.error(
                f"Processing failed: {e}"
            )