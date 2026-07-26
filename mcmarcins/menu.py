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


@dataclass(frozen=True)
class MenuSection:
    title: str
    items: tuple[MenuItem, ...]


def _resolve_image(raw: str | None) -> Path | None:
    if not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        path = APP_DIR / path
    return path if path.is_file() else None


def _parse_item(raw: dict) -> MenuItem:
    image_raw = raw.get("image") or raw.get("image_url")
    max_available = raw.get("max_available")
    return MenuItem(
        id=str(raw["id"]),
        name=str(raw["name"]),
        description=str(raw.get("description") or ""),
        image=_resolve_image(str(image_raw) if image_raw else None),
        max_available=int(max_available) if max_available is not None else None,
    )


def load_menu() -> list[MenuSection]:
    """Load menu sections and items from menu.yaml."""
    with MENU_PATH.open(encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    sections: list[MenuSection] = []

    if "sections" in data:
        for raw_section in data.get("sections") or []:
            items = tuple(_parse_item(raw) for raw in (raw_section.get("items") or []))
            sections.append(
                MenuSection(
                    title=str(raw_section.get("title") or "Menu"),
                    items=items,
                )
            )
    else:
        # Legacy flat `items:` list → single "Menu" section.
        items = tuple(_parse_item(raw) for raw in (data.get("items") or []))
        sections.append(MenuSection(title="Menu", items=items))

    return sections


def all_items(sections: list[MenuSection] | None = None) -> list[MenuItem]:
    """Flatten all menu items across sections."""
    if sections is None:
        sections = load_menu()
    return [item for section in sections for item in section.items]


def get_item(item_id: str) -> MenuItem | None:
    """Return a menu item by id, or None if missing."""
    for item in all_items():
        if item.id == item_id:
            return item
    return None
