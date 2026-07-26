from datetime import datetime
from typing import Annotated, Any

from bson import ObjectId
from pydantic import BeforeValidator

# A string type that accepts ObjectId or str and always serializes to str.
PyObjectId = Annotated[str, BeforeValidator(lambda v: str(v))]


def serialize_doc(doc: dict[str, Any] | None) -> dict[str, Any] | None:
    """Convert a MongoDB document into a JSON-serializable dict."""
    if doc is None:
        return None
    doc = dict(doc)
    if "_id" in doc:
        doc["id"] = str(doc.pop("_id"))
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            doc[key] = str(value)
        elif isinstance(value, datetime):
            doc[key] = value.isoformat()
    return doc
