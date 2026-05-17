import zipfile
from io import BytesIO


def create_zip(files_dict):
    """
    Create ZIP from dictionary.

    Example:
    {
        "file1.csv": bytes,
        "file2.csv": bytes
    }
    """

    zip_buffer = BytesIO()

    with zipfile.ZipFile(
        zip_buffer,
        mode="w",
        compression=zipfile.ZIP_DEFLATED
    ) as zip_file:

        for file_name, file_bytes in files_dict.items():

            if not isinstance(file_bytes, bytes):
                raise ValueError(
                    f"{file_name} is not bytes data"
                )

            zip_file.writestr(
                file_name,
                file_bytes
            )

    zip_buffer.seek(0)

    return zip_buffer


def dataframe_to_csv_bytes(df):
    """
    Convert Polars DataFrame to UTF-8 CSV bytes.
    """

    return (
        df.write_csv()
        .encode("utf-8")
    )