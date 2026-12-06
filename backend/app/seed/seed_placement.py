# Why: loads placement_items.json into the table. Safe to run many times (upsert),
# and it NEVER touches review_status, so an expert's approval is not undone.
import json
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import PlacementItem


def main() -> None:
    rows = json.loads((Path(__file__).parent / "placement_items.json").read_text(encoding="utf-8"))
    db = SessionLocal()
    try:
        for r in rows:
            item = db.scalar(select(PlacementItem).where(PlacementItem.item_key == r["item_key"]))
            if item is None:
                db.add(PlacementItem(item_key=r["item_key"], module_number=r["module_number"],
                                     sort_order=r["sort_order"]))  # starts as 'draft'
            else:
                item.module_number = r["module_number"]
                item.sort_order = r["sort_order"]
        db.commit()
        print(f"Seeded {len(rows)} placement items.")
    finally:
        db.close()


if __name__ == "__main__":
    main()