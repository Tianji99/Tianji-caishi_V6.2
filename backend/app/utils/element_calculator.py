# backend/app/utils/element_calculator.py
"""Five Element relationship utilities."""

PRODUCES = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
CONTROLS = {"Wood": "Earth", "Earth": "Water", "Water": "Fire", "Fire": "Metal", "Metal": "Wood"}
WEAKENS  = {v: k for k, v in PRODUCES.items()}   # reverse of produces
EXHAUSTED= {v: k for k, v in CONTROLS.items()}   # reverse of controls


def get_element_relation(source: str, target: str) -> str:
    """Return relationship from source to target element."""
    if source == target:              return "same"
    if PRODUCES.get(source) == target: return "produces"
    if CONTROLS.get(source) == target: return "controls"
    if WEAKENS.get(source)  == target: return "weakens"
    if EXHAUSTED.get(source)== target: return "exhausted_by"
    return "neutral"


def element_score(source: str, target: str) -> int:
    """Score modifier based on relationship: +10, +5, 0, -5, -10."""
    rel = get_element_relation(source, target)
    return {"same": 5, "produces": 10, "weakens": -5,
            "controls": -10, "exhausted_by": -5, "neutral": 0}.get(rel, 0)


ELEMENT_COLORS = {
    "Wood":  "#22c55e",
    "Fire":  "#ef4444",
    "Earth": "#eab308",
    "Metal": "#94a3b8",
    "Water": "#3b82f6",
}

ELEMENT_SECTORS = {
    "Wood":  ["Technology", "Agriculture", "Forestry", "Healthcare"],
    "Fire":  ["Energy", "F&B", "Entertainment", "Media"],
    "Earth": ["Property", "Mining", "Construction", "Agriculture"],
    "Metal": ["Finance", "Banking", "Gold", "Crypto PoW"],
    "Water": ["FX", "Bonds", "Shipping", "Beverages"],
}
