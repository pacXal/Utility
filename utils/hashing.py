import hashlib

from utils.constants import HASH_SEPARATOR


def create_row_hash(values):
    """
    Create stable SHA256 hash from row values.
    """

    joined_values = HASH_SEPARATOR.join(
        [str(v) for v in values]
    )

    return hashlib.sha256(
        joined_values.encode("utf-8")
    ).hexdigest()


def create_column_hash(row_dict, columns):
    """
    Create hash using selected columns only.
    """

    values = []

    for col in columns:

        value = row_dict.get(col, "")

        values.append(str(value))

    joined_values = HASH_SEPARATOR.join(values)

    return hashlib.sha256(
        joined_values.encode("utf-8")
    ).hexdigest()