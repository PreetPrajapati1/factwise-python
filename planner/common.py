"""Shared request validation and JSON helpers."""
import json
from datetime import datetime, timezone
from uuid import uuid4

def parse_request(request):
    if not isinstance(request, str):
        raise TypeError("request must be a JSON string")
    try:
        data = json.loads(request)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("request must contain valid JSON") from exc
    if not isinstance(data, dict):
        raise ValueError("request JSON must be an object")
    return data

def json_result(value):
    return json.dumps(value, ensure_ascii=False)

def new_id():
    return str(uuid4())

def now_string():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def required_string(data, key, max_length, *, allow_empty=False):
    value = data.get(key)
    if not isinstance(value, str):
        raise ValueError(f"'{key}' is required and must be a string")
    value = value.strip()
    if not value and not allow_empty:
        raise ValueError(f"'{key}' cannot be empty")
    if len(value) > max_length:
        raise ValueError(f"'{key}' must be at most {max_length} characters")
    return value

def supplied_time(data):
    value = data.get("creation_time")
    if value is None or value == "":
        return now_string()
    if not isinstance(value, str):
        raise ValueError("'creation_time' must be a string")
    return value
