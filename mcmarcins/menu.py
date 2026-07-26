"""Load menu YAML and compute stock availability."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

import db

APP_DIR = Path(__file__).resolve().parent
MENU_PATH = APP_DIR / "menu.yaml"


@dataclass(frozen=True)
class MenuItem:
    id: str
    name: str
    description: str
    image: Path | None
    max_available: int | None

    def remaining(self) -> int | None:
        """Return remaining stock, or None if unlimited."""
        if self.max_available is None:
            return None
        return max(0, self.max_available - db.count_orders_for_item(self.id))

    def is_available(self) -> bool:
        remaining = self.remaining()
        return remaining is None or remaining > 0


def _resolve_image(raw: str | None) -> Path | None:
    if not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        path = APP_DIR / path
    return path if path.is_file() else None


def load_menu() -> list[MenuItem]:
    """Load menu items from menu.yaml."""
    with MENU_PATH.open(encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    items: list[MenuItem] = []
    for raw in data.get("items", []):
        # Prefer `image`; fall back to legacy `image_url` for older configs.
        image_raw = raw.get("image") or raw.get("image_url")
        max_available = raw.get("max_available")
        items.append(
            MenuItem(
                id=str(raw["id"]),
                name=str(raw["name"]),
                description=str(raw.get("description") or ""),
                image=_resolve_image(str(image_raw) if image_raw else None),
                max_available=int(max_available) if max_available is not None else None,
            )
        )
    return items


def get_item(item_id: str) -> MenuItem | None:
    """Return a menu item by id, or None if missing."""
    for item in load_menu():
        if item.id == item_id:
            return item
    return None
