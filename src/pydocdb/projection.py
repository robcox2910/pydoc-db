"""Field projection for PyDocDB.

Imagine you're reading a newspaper. Sometimes you only want to see the
headlines without reading the entire article. Projection works the same
way -- it lets you pick which fields you want to see from a document,
so you don't have to deal with all the extra information.

You can either:
- **Include** only the fields you want (like "show me just the name and age")
- **Exclude** specific fields (like "show me everything except the password")

The ``_id`` field is always included by default (unless you explicitly exclude it).
One projection can't do both: mixing 1s and 0s raises ``InvalidProjectionError``,
just like MongoDB. ``_id`` is the exception and may be 0 or 1 in either mode.
"""

from pydocdb.document import DocumentData, extract_field
from pydocdb.errors import InvalidProjectionError

__all__ = ["EXCLUDE", "INCLUDE", "apply_projection", "check_projection", "extract_field"]

# Projection values: 1 means include, 0 means exclude
INCLUDE: int = 1
EXCLUDE: int = 0


def apply_projection(
    doc_data: DocumentData,
    projection: dict[str, int],
) -> DocumentData:
    """Apply a field projection to a document's data.

    Like choosing which columns to show in a spreadsheet -- you can pick
    specific columns to display or hide columns you don't need.

    Args:
        doc_data: The full document data dictionary.
        projection: A dict mapping field names to 1 (include) or 0 (exclude).

    Returns:
        A new dictionary with only the requested fields.

    Raises:
        InvalidProjectionError: If the projection mixes 1s and 0s.

    """
    if not projection:
        return dict(doc_data)

    if check_projection(projection) == INCLUDE:
        return _apply_inclusion(doc_data, projection)
    return _apply_exclusion(doc_data, projection)


def check_projection(projection: dict[str, int]) -> int:
    """Return the projection's mode, INCLUDE or EXCLUDE, refusing a mix of both.

    ``_id`` doesn't count: it may be switched off in include mode (or on in
    exclude mode), just as MongoDB allows.

    Args:
        projection: A dict mapping field names to 1 (include) or 0 (exclude).

    Returns:
        INCLUDE if any field (other than ``_id``) is 1, otherwise EXCLUDE.

    Raises:
        InvalidProjectionError: If some fields are 1 and others are 0.

    """
    included = [field for field, value in projection.items() if field != "_id" and value == INCLUDE]
    excluded = [field for field, value in projection.items() if field != "_id" and value == EXCLUDE]
    if included and excluded:
        msg = (
            f"Cannot mix include (1) and exclude (0) in one projection: "
            f"{excluded[0]!r} is 0 but {included[0]!r} is 1 (only '_id' may differ)"
        )
        raise InvalidProjectionError(msg)
    return INCLUDE if included else EXCLUDE


def _apply_inclusion(
    doc_data: DocumentData,
    projection: dict[str, int],
) -> DocumentData:
    """Apply an inclusion projection -- only keep listed fields.

    Args:
        doc_data: The full document data.
        projection: Fields to include (value=1).

    Returns:
        A dict with only the included fields.

    """
    result: DocumentData = {}

    # _id is included by default unless explicitly excluded
    if projection.get("_id", INCLUDE) != EXCLUDE and "_id" in doc_data:
        result["_id"] = doc_data["_id"]

    for field, value in projection.items():
        if field == "_id":
            continue
        if value == INCLUDE and field in doc_data:
            result[field] = doc_data[field]

    return result


def _apply_exclusion(
    doc_data: DocumentData,
    projection: dict[str, int],
) -> DocumentData:
    """Apply an exclusion projection -- remove listed fields.

    Args:
        doc_data: The full document data.
        projection: Fields to exclude (value=0).

    Returns:
        A dict with the excluded fields removed.

    """
    result: DocumentData = dict(doc_data)

    for field, value in projection.items():
        if value == EXCLUDE and field in result:
            del result[field]

    return result
