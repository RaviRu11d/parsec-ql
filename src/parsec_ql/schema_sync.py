from astroquery.gaia import Gaia
import numpy as np
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "dr4_schema.json"

V1_TABLES = [
    "gaiadr4.gaia_source",
    "gaiadr4.all_source_flags",
    "gaiadr4.ap_class",
    "gaiadr4.sso_source",
    "gaiadr4.sso_observation",
]

def clean_text(val) -> str | None:
    if val is None or np.ma.is_masked(val):
        return None
    if isinstance(val, bytes):
        text = val.decode("utf-8")
    else:
        text = str(val)
    text = text.strip()
    if text == "":
        return None
    return text

def sync_schema(output_path: Path = DEFAULT_OUTPUT) -> None:
    in_clause = ", ".join(f"'{t}'" for t in V1_TABLES)
    query = f"""
    SELECT
        table_name,
        column_name,
        datatype,
        unit,
        description,
        indexed
    FROM tap_schema.columns
    WHERE table_name IN ({in_clause})
    ORDER BY table_name, column_index
    """

    job = Gaia.launch_job_async(query)
    results = job.get_results()


    schema: dict[str, list[dict]] = {}

    for row in results:
        raw_indexed = row["indexed"]
        is_indexed = False if raw_indexed is None or np.ma.is_masked(raw_indexed) else bool(int(raw_indexed))

        table_name = clean_text(row["table_name"])
        if table_name is None:
            continue

        schema.setdefault(table_name, []).append({
            "column_name": clean_text(row["column_name"]),
            "datatype": clean_text(row["datatype"]),
            "unit": clean_text(row["unit"]),
            "description": clean_text(row["description"]),
            "indexed": is_indexed,
        })

    missing = set(V1_TABLES) - set(schema.keys())
    if missing:
        raise RuntimeError(f"Missing expected tables: {sorted(missing)}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(schema, indent=2), encoding="utf-8")

    print(f"Synced {len(schema)} tables -> {output_path}")
    for table_name, columns in schema.items():
        indexed_count = sum(1 for col in columns if col["indexed"])
        print(f"  {table_name}: {len(columns)} columns ({indexed_count} indexed)")

if __name__ == "__main__":
    sync_schema()
