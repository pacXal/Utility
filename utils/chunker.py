import streamlit as st
import polars as pl
import math
from io import BytesIO
import zipfile

from utils.file_reader import (
    read_csv_file,
    read_excel,
    get_extension
)


def chunker_page():

    st.header("📦 CSV / Excel Chunker")

    uploaded_file = st.file_uploader(
        "Upload File",
        type=["csv", "xlsx", "xls"]
    )

    if not uploaded_file:
        return

    extension = get_extension(uploaded_file.name)

    try:

        with st.spinner("Reading file..."):

            if extension == ".csv":
                df = read_csv_file(uploaded_file)

            else:
                df = pl.from_pandas(
                    read_excel(uploaded_file)
                )

        st.success("✅ File Loaded Successfully")

    except Exception as e:
        st.error(f"Error reading file: {e}")
        return

    total_rows = len(df)

    st.metric("Total Rows", f"{total_rows:,}")

    split_mode = st.radio(
        "Split Method",
        ["Rows per chunk", "Number of chunks"]
    )

    if split_mode == "Rows per chunk":

        chunk_size = st.number_input(
            "Rows per chunk",
            min_value=1,
            value=min(100000, max(total_rows, 1)),
            step=1
        )

        total_chunks = math.ceil(
            total_rows / chunk_size
        )

    else:

        total_chunks = st.number_input(
            "Number of chunks",
            min_value=1,
            value=5,
            step=1
        )

        chunk_size = math.ceil(
            total_rows / total_chunks
        )

    st.info(
        f"""
        Total Rows: {total_rows:,}

        Chunk Size: {chunk_size:,}

        Total Chunks: {total_chunks:,}
        """
    )

    if st.button(
        "🚀 Generate Chunks",
        use_container_width=True
    ):

        try:

            zip_buffer = BytesIO()

            with zipfile.ZipFile(
                zip_buffer,
                "w",
                zipfile.ZIP_DEFLATED
            ) as zip_file:

                progress = st.progress(0)

                for i in range(total_chunks):

                    start_idx = i * chunk_size
                    end_idx = min(
                        (i + 1) * chunk_size,
                        total_rows
                    )

                    chunk_df = df.slice(
                        offset=start_idx,
                        length=end_idx - start_idx
                    )

                    csv_bytes = (
                        chunk_df.write_csv()
                        .encode("utf-8")
                    )

                    zip_file.writestr(
                        f"chunk_{i + 1}.csv",
                        csv_bytes
                    )

                    progress.progress(
                        (i + 1) / total_chunks
                    )

            zip_buffer.seek(0)

            st.success(
                "✅ Chunks generated successfully"
            )

            st.download_button(
                label="⬇️ Download ZIP",
                data=zip_buffer,
                file_name="chunks.zip",
                mime="application/zip",
                use_container_width=True
            )

        except Exception as e:
            st.error(f"Processing failed: {e}")