"""Load menu YAML and compute stock availability from shared resources."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

import db

APP_DIR = Path(__file__).resolve().parent
MENU_PATH = APP_DIR / "menu.yaml"

# Populated by load_menu(); used by MenuItem.remaining().
_RESOURCES: dict[str, int] = {}
_ITEM_RECIPES: dict[str, tuple[str, ...]] = {}


@dataclass(frozen=True)
class MenuItem:
    id: str
    name: str
    description: str
    image: Path | None
    resources: tuple[str, ...]

    def remaining(self) -> int | None:
        """Return how many more of this item can be ordered, or None if unlimited."""
        if not self.resources:
            return None
        stocks = _resource_remaining()
        return min(stocks.get(name, 0) for name in self.resources)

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


def _parse_resources(raw: object) -> tuple[str, ...]:
    if not raw:
        return ()
    if not isinstance(raw, list):
        raise TypeError(f"item resources must be a list, got {type(raw).__name__}")
    return tuple(str(name) for name in raw)


def _parse_item(raw: dict) -> MenuItem:
    image_raw = raw.get("image") or raw.get("image_url")
    return MenuItem(
        id=str(raw["id"]),
        name=str(raw["name"]),
        description=str(raw.get("description") or ""),
        image=_resolve_image(str(image_raw) if image_raw else None),
        resources=_parse_resources(raw.get("resources")),
    )


def _parse_resource_pool(raw: object) -> dict[str, int]:
    if not raw:
        return {}
    if not isinstance(raw, dict):
        raise TypeError(f"resources must be a mapping, got {type(raw).__name__}")
    return {str(name): int(amount) for name, amount in raw.items()}


def _resource_remaining() -> dict[str, int]:
    """Return remaining stock for each configured resource."""
    if not _RESOURCES:
        return {}

    order_counts = db.count_orders_by_item()
    used = {name: 0 for name in _RESOURCES}
    for item_id, recipe in _ITEM_RECIPES.items():
        count = order_counts.get(item_id, 0)
        if count == 0:
            continue
        for name in recipe:
            if name in used:
                used[name] += count

    return {name: max(0, initial - used[name]) for name, initial in _RESOURCES.items()}


def load_menu() -> list[MenuSection]:
    """Load menu sections and items from menu.yaml."""
    global _RESOURCES, _ITEM_RECIPES

    with MENU_PATH.open(encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    resources = _parse_resource_pool(data.get("resources"))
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

    recipes = {
        item.id: item.resources for section in sections for item in section.items
    }
    unknown = sorted(
        {
            name
            for recipe in recipes.values()
            for name in recipe
            if name not in resources
        }
    )
    if unknown:
        raise ValueError(
            "menu items reference unknown resources: " + ", ".join(unknown)
        )

    _RESOURCES = resources
    _ITEM_RECIPES = recipes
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
