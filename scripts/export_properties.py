"""Export Property records from local SQLite database in read-only mode."""

from decimal import Decimal
import json
from pathlib import Path
import sqlite3
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "db.sqlite3"
DEFAULT_OUTPUT_PATH = BASE_DIR / "properties" / "data" / "properties_export.json"
MEDIA_ROOT = BASE_DIR / "media"

EXPORT_FIELDS = (
    "title",
    "description",
    "property_type",
    "address",
    "city",
    "state",
    "postal_code",
    "monthly_rent",
    "security_deposit",
    "bedrooms",
    "bathrooms",
    "area_sqft",
    "image",
    "status",
)


def _format_decimal(value):
    return f"{Decimal(str(value)):.2f}"


def export_properties(db_path=DEFAULT_DB_PATH, output_path=DEFAULT_OUTPUT_PATH):
    """Read Property rows from SQLite (read-only) and write portable JSON without PKs."""
    db_path = Path(db_path).resolve()
    output_path = Path(output_path).resolve()

    if not db_path.exists():
        raise FileNotFoundError(f"SQLite database not found: {db_path}")

    ro_uri = f"{db_path.as_uri()}?mode=ro"
    conn = sqlite3.connect(ro_uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        columns_sql = ", ".join(EXPORT_FIELDS)
        rows = conn.execute(
            f"SELECT id, {columns_sql} FROM properties_property ORDER BY id ASC"
        ).fetchall()
    finally:
        conn.close()

    exported_records = []
    missing_images = []

    for row in rows:
        image_rel_path = row["image"] or ""
        if image_rel_path:
            image_file = MEDIA_ROOT / image_rel_path
            if not image_file.is_file():
                missing_images.append((row["id"], row["title"], image_rel_path))

        exported_records.append(
            {
                "title": row["title"],
                "description": row["description"],
                "property_type": row["property_type"],
                "address": row["address"],
                "city": row["city"],
                "state": row["state"],
                "postal_code": row["postal_code"],
                "monthly_rent": _format_decimal(row["monthly_rent"]),
                "security_deposit": _format_decimal(row["security_deposit"]),
                "bedrooms": int(row["bedrooms"]),
                "bathrooms": int(row["bathrooms"]),
                "area_sqft": int(row["area_sqft"]),
                "image": image_rel_path,
                "status": row["status"],
            }
        )

    if missing_images:
        missing_desc = ", ".join(
            f"ID {pid} ({title}): {path}" for pid, title, path in missing_images
        )
        raise FileNotFoundError(
            f"Referenced property image file(s) missing under {MEDIA_ROOT}: {missing_desc}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "model": "properties.Property",
        "count": len(exported_records),
        "properties": exported_records,
    }
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return exported_records, output_path


def main():
    records, out_file = export_properties()
    print(f"Exported {len(records)} properties to {out_file}")
    for idx, prop in enumerate(records, start=1):
        print(
            f"  {idx}. {prop['title']} | {prop['city']} | {prop['status']} | image={prop['image']}"
        )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Export failed: {exc}", file=sys.stderr)
        sys.exit(1)
