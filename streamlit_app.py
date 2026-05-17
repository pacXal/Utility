import streamlit as st
from utils.helpers import ensure_directory

from utils.constants import (
    TEMP_FOLDER,
    OUTPUT_FOLDER,
    LOG_FOLDER
)

from utils.chunker import (
    chunker_page
)

from utils.merger import (
    merger_page
)

from utils.sequential_dedupe import (
    sequential_dedupe_page
)


st.set_page_config(
    page_title="Data Utility Suite",
    page_icon="📂",
    layout="wide"
)
ensure_directory(TEMP_FOLDER)
ensure_directory(OUTPUT_FOLDER)
ensure_directory(LOG_FOLDER)
st.title("📂 Data Utility Suite")

st.markdown(
    """
    High-performance CSV / Excel utilities
    for chunking, merging, cleaning,
    and sequential deduplication.
    """
)

selected_tool = st.sidebar.radio(
    "Choose Tool",
    [
        "CSV / Excel Chunker",
        "Merger & Cleaner",
        "Sequential Deduplicator"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    """
    Recommended:
    - CSV for very large files
    - UTF-8 encoding
    - Avoid Excel for 5M+ rows
    """
)

if selected_tool == "CSV / Excel Chunker":

    chunker_page()

elif selected_tool == "Merger & Cleaner":

    merger_page()

elif selected_tool == "Sequential Deduplicator":

    sequential_dedupe_page()