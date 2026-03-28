# backend/app/utils/hidden_stems.py
# Hidden Stems (地支藏干 HSZG) — Fix ACC-01
# Each Earthly Branch contains 1-3 hidden Heavenly Stems
# Main stem (本气) has full weight, secondary (中气) 0.6, residual (余气) 0.3

STEM_ELEMENTS = {
    "甲": "Wood",  "乙": "Wood",
    "丙": "Fire",  "丁": "Fire",
    "戊": "Earth", "己": "Earth",
    "庚": "Metal", "辛": "Metal",
    "壬": "Water", "癸": "Water",
}

# Format: branch → [(stem, weight), ...]  weight: main=1.0, secondary=0.6, residual=0.3
# ✅ KODE BENAR — BUG-09: Normalisasi weights sehingga sum = 1.0 untuk setiap branch
HIDDEN_STEMS_RAW: dict = {
    "子": [("癸", 1.0)],
    "丑": [("己", 0.6), ("癸", 0.3), ("辛", 0.3)],
    "寅": [("甲", 1.0), ("丙", 0.3), ("戊", 0.3)],
    "卯": [("乙", 1.0)],
    "辰": [("戊", 0.6), ("乙", 0.3), ("癸", 0.3)],
    "巳": [("丙", 1.0), ("庚", 0.3), ("戊", 0.3)],
    "午": [("丁", 1.0), ("己", 0.6)],
    "未": [("己", 0.6), ("丁", 0.3), ("乙", 0.3)],
    "申": [("庚", 1.0), ("壬", 0.3), ("戊", 0.3)],
    "酉": [("辛", 1.0)],
    "戌": [("戊", 0.6), ("辛", 0.3), ("丁", 0.3)],
    "亥": [("壬", 1.0), ("甲", 0.6)],
}

# Normalisasi weights
HIDDEN_STEMS: dict = {}
for branch, stems_weights in HIDDEN_STEMS_RAW.items():
    total = sum(w for _, w in stems_weights)
    normalized = [(stem, round(w / total, 3)) for stem, w in stems_weights]
    HIDDEN_STEMS[branch] = normalized

PRODUCES = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
CONTROLS = {"Wood": "Earth", "Earth": "Water", "Water": "Fire", "Fire": "Metal", "Metal": "Wood"}


def get_hidden_stems(branch: str) -> list:
    """Return list of (stem, weight) for a branch."""
    return HIDDEN_STEMS.get(branch, [])


def get_hidden_elements(branch: str) -> dict:
    """Return {element: total_weight} for a branch including all hidden stems."""
    result: dict = {}
    for stem, weight in HIDDEN_STEMS.get(branch, []):
        elem = STEM_ELEMENTS[stem]
        result[elem] = result.get(elem, 0) + weight
    return result


def calc_element_distribution_v2(stems: list, branches: list) -> dict:
    """
    v6.2: Calculate element distribution including hidden stems.
    stems: list of Heavenly Stem characters e.g. ['甲','乙','丙','丁']
    branches: list of Earthly Branch characters e.g. ['子','寅','午','申']
    Returns: {element: score} — higher score = stronger element presence
    """
    dist = {"Wood": 0.0, "Fire": 0.0, "Earth": 0.0, "Metal": 0.0, "Water": 0.0}

    # Stems contribute full weight (same as v6.1)
    for s in stems:
        e = STEM_ELEMENTS.get(s)
        if e:
            dist[e] += 1.0

    # Branches: surface (0.3) + hidden stems (0.5 total, distributed by weight)
    for b in branches:
        hidden = HIDDEN_STEMS.get(b, [])
        if not hidden:
            continue
        total_hidden_weight = sum(w for _, w in hidden)
        for stem, weight in hidden:
            elem = STEM_ELEMENTS[stem]
            # Surface element gets 0.3, hidden portion gets up to 0.5
            contribution = (weight / total_hidden_weight) * 0.5
            if stem == hidden[0][0]:  # main hidden stem also carries surface
                contribution += 0.3
            dist[elem] = dist.get(elem, 0) + contribution

    return {k: round(v, 2) for k, v in dist.items()}


def calc_dm_strength_v2(dm_elem: str, month_branch: str,
                         stems: list, branches: list) -> str:
    """
    v6.2: Calculate Day Master strength including hidden stems.
    Replaces v6.1 _calc_dm_strength() which ignored hidden stems.
    Returns: 'strong' | 'balanced' | 'weak'
    """
    score = 0.0

    # Season/month assessment (same logic as v6.1, already correct)
    SEASON_STRENGTH = {
        "Wood":  {"strong": ["寅","卯"], "alive": ["亥","子"], "rest": ["巳","午"], "drain": ["辰","戌","丑","未"], "dead": ["申","酉"]},
        "Fire":  {"strong": ["巳","午"], "alive": ["寅","卯"], "rest": ["辰","戌","丑","未"], "drain": ["申","酉"], "dead": ["亥","子"]},
        "Earth": {"strong": ["辰","戌","丑","未"], "alive": ["巳","午"], "rest": ["申","酉"], "drain": ["亥","子"], "dead": ["寅","卯"]},
        "Metal": {"strong": ["申","酉"], "alive": ["辰","戌","丑","未"], "rest": ["亥","子"], "drain": ["寅","卯"], "dead": ["巳","午"]},
        "Water": {"strong": ["亥","子"], "alive": ["申","酉"], "rest": ["寅","卯"], "drain": ["巳","午"], "dead": ["辰","戌","丑","未"]},
    }
    season = SEASON_STRENGTH.get(dm_elem, {})
    if month_branch in season.get("strong", []):   score += 3.0
    elif month_branch in season.get("alive", []):  score += 2.0
    elif month_branch in season.get("rest", []):   score += 0.0
    elif month_branch in season.get("drain", []):  score -= 1.0
    elif month_branch in season.get("dead", []):   score -= 2.0

    # Stems support/clash
    for s in stems:
        elem = STEM_ELEMENTS.get(s, "")
        if elem == dm_elem:                         score += 1.0
        elif PRODUCES.get(elem) == dm_elem:         score += 0.8
        elif CONTROLS.get(elem) == dm_elem:         score -= 0.8

    # Branches — NOW including hidden stems (v6.2 improvement)
    for b in branches:
        for stem, weight in HIDDEN_STEMS.get(b, []):
            elem = STEM_ELEMENTS[stem]
            if elem == dm_elem:
                score += weight * 0.7
            elif PRODUCES.get(elem) == dm_elem:
                score += weight * 0.5
            elif CONTROLS.get(elem) == dm_elem:
                score -= weight * 0.5

    if score >= 5.0:   return "strong"
    if score >= 2.0:   return "balanced"
    return "weak"


def get_useful_god_v2(dm_elem: str, strength: str,
                       elem_distribution: dict) -> str:
    """
    v6.2: More accurate Useful God calculation using element distribution.
    For weak DM: need production or same element.
    For strong DM: need control or exhaustion.
    """
    if strength == "strong":
        # Strong DM → use what it controls (控) or what it produces (食傷)
        controller = CONTROLS.get(dm_elem, "Water")  # what DM controls = 財星
        # Check if controller element is present; if not, use what exhausts DM
        exhausts = PRODUCES.get(dm_elem, "Earth")    # food/injury god = 食傷
        # Prefer 財星 (controlled by DM) if it exists in chart
        if elem_distribution.get(controller, 0) > 0:
            return controller
        return exhausts
    else:
        # Weak DM → need production (印) or same element (比劫)
        producer_elem = {v: k for k, v in PRODUCES.items()}.get(dm_elem, dm_elem)
        # Check which is stronger in chart
        same_score   = elem_distribution.get(dm_elem, 0)
        produce_score = elem_distribution.get(producer_elem, 0)
        if produce_score >= same_score:
            return producer_elem
        return dm_elem  # same element (比劫) as useful god