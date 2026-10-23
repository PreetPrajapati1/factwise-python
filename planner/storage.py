"""Small JSON-file persistence layer. All application data stays under ../db."""
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
DB_DIR.mkdir(parents=True, exist_ok=True)

def _path(collection):
    if collection not in {"users", "teams", "boards", "tasks"}:
        raise ValueError("Unknown data collection")
    return DB_DIR / f"{collection}.json"

def read_all(collection):
    path = _path(collection)
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as f:
            value = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Could not read persisted {collection} data") from exc
    if not isinstance(value, list):
        raise RuntimeError(f"Persisted {collection} data must be a JSON list")
    return value

def write_all(collection, records):
    """Atomically replace a collection file to avoid partially-written JSON."""
    path = _path(collection)
    fd, temp_path = tempfile.mkstemp(prefix=path.name, suffix=".tmp", dir=str(DB_DIR))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(temp_path, path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def get_by_id(collection, item_id):
    for record in read_all(collection):
        if record.get("id") == item_id:
            return record
    return None

def require_by_id(collection, item_id, label=None):
    record = get_by_id(collection, item_id)
    if record is None:
        raise ValueError(f"{label or collection[:-1].capitalize()} not found: {item_id}")
    return record
