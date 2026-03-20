# backend/app/engines/fengshui_engine.py
# Feng Shui Engine (風水) — Kua Number & Flying Stars
# Berdasarkan METAPHYSICS_SPEC.md Section 4

from datetime import datetime
from typing import Dict, Any

KUA_DIRECTIONS = {
    1: {"sheng_qi":"SE","tian_yi":"E","yan_nian":"S","fu_wei":"N",
        "bad":["W","NE","NW","SW"],"group":"East"},
    2: {"sheng_qi":"NE","tian_yi":"W","yan_nian":"NW","fu_wei":"SW",
        "bad":["E","SE","S","N"],"group":"West"},
    3: {"sheng_qi":"S","tian_yi":"N","yan_nian":"SE","fu_wei":"E",
        "bad":["NE","W","SW","NW"],"group":"East"},
    4: {"sheng_qi":"N","tian_yi":"S","yan_nian":"E","fu_wei":"SE",
        "bad":["SW","NW","W","NE"],"group":"East"},
    5: {"sheng_qi":"NE","tian_yi":"W","yan_nian":"NW","fu_wei":"SW",
        "bad":["E","SE","S","N"],"group":"West"},  # male = same as 2
    6: {"sheng_qi":"W","tian_yi":"NE","yan_nian":"SW","fu_wei":"NW",
        "bad":["E","SE","S","N"],"group":"West"},
    7: {"sheng_qi":"NW","tian_yi":"SW","yan_nian":"NE","fu_wei":"W",
        "bad":["E","SE","S","N"],"group":"West"},
    8: {"sheng_qi":"SW","tian_yi":"NW","yan_nian":"W","fu_wei":"NE",
        "bad":["N","S","E","SE"],"group":"West"},
    9: {"sheng_qi":"E","tian_yi":"SE","yan_nian":"N","fu_wei":"S",
        "bad":["NE","W","SW","NW"],"group":"East"},
}

# Flying Stars Period 9 (2024-2043)
ANNUAL_CENTER_STAR = {
    2024:2,2025:1,2026:9,2027:8,2028:7,2029:6,2030:5,
    2031:4,2032:3,2033:2,2034:1,2035:9,2036:8,2037:7,
    2038:6,2039:5,2040:4,2041:3,2042:2,2043:1,
}

STAR_TRADING = {
    1: {"name":"White","desc":"Wealth water — FX, liquid, adaptable","score":70,"element":"Water"},
    2: {"name":"Black","desc":"Illness — avoid, health issues","score":20,"element":"Earth"},
    3: {"name":"Jade","desc":"Conflict — disputes, lawsuit risk","score":25,"element":"Wood"},
    4: {"name":"Green","desc":"Romance/Study — research, info gathering","score":60,"element":"Wood"},
    5: {"name":"Yellow","desc":"Misfortune — most inauspicious AVOID","score":10,"element":"Earth"},
    6: {"name":"White6","desc":"Heaven — authority, metal sector","score":75,"element":"Metal"},
    7: {"name":"Red","desc":"Robbery — theft, loss, past luck","score":30,"element":"Metal"},
    8: {"name":"White8","desc":"Prosperity — current best wealth star","score":90,"element":"Earth"},
    9: {"name":"Purple","desc":"Future wealth — growth, fire sector","score":85,"element":"Fire"},
}

# Palace sequence for flying stars (1=N, 2=SW, 3=E, 4=SE, 5=C, 6=NW, 7=W, 8=NE, 9=S)
PALACE_POSITIONS = {1:"N",2:"SW",3:"E",4:"SE",5:"Center",6:"NW",7:"W",8:"NE",9:"S"}


class FengShuiEngine:
    """Feng Shui Engine — Environmental Energy"""

    def calculate_chart(self, kua_number: int, current_date: datetime) -> Dict:
        if kua_number is None:
            kua_number = 5
        kua_number = max(1, min(9, int(kua_number)))

        dirs = KUA_DIRECTIONS.get(kua_number, KUA_DIRECTIONS[5])
        annual_center = ANNUAL_CENTER_STAR.get(current_date.year, 9)

        # Build flying stars grid for this year
        flying_grid = self._build_flying_grid(annual_center)

        # Find star at facing direction (use Sheng Qi as default facing)
        facing_dir = dirs["sheng_qi"]
        star_at_facing = self._get_star_at_direction(flying_grid, facing_dir)

        return {
            "kua_number": kua_number,
            "kua_group":  dirs["group"],
            "favorable_directions": {
                "sheng_qi":  dirs["sheng_qi"],
                "tian_yi":   dirs["tian_yi"],
                "yan_nian":  dirs["yan_nian"],
                "fu_wei":    dirs["fu_wei"],
            },
            "bad_directions": dirs["bad"],
            "annual_center_star":   annual_center,
            "star_at_facing":       star_at_facing,
            "star_trading_info":    STAR_TRADING.get(star_at_facing, {}),
            "flying_stars": {
                "current": annual_center,
                "future":  (annual_center % 9) + 1,
                "past":    (annual_center - 2) % 9 + 1,
            },
            "flying_grid": flying_grid,
            "elemental_balance": self._calc_elemental_balance(flying_grid),
        }

    def calculate_energy_score(self, chart: Dict, profile: Any = None) -> int:
        score = 50
        kua = chart.get("kua_number", 5)
        dirs = KUA_DIRECTIONS.get(kua, KUA_DIRECTIONS[5])

        # Sheng Qi = best direction bonus
        star_facing = chart.get("star_at_facing", 5)
        star_score  = STAR_TRADING.get(star_facing, {}).get("score", 50)

        # Blend Kua alignment + flying star quality
        score = 0.5 * 65 + 0.5 * star_score  # base 65 (good Kua) + star quality

        # Bonus jika user useful god selaras dengan Kua group element
        if profile:
            useful = getattr(profile, 'useful_god', None)
            kua_elem = "Wood" if dirs["group"] == "East" else "Metal"
            if useful == kua_elem:
                score += 12
            elif useful in ["Fire","Water"]:
                score += 5

        # Period 9 bonus: star 8 and 9 are extra powerful
        center = chart.get("annual_center_star", 9)
        if center in [8, 9]:
            score += 8

        return max(0, min(100, round(score)))

    def _build_flying_grid(self, center_star: int) -> Dict[int, Dict]:
        # Sequence: 5→6→7→8→9→1→2→3→4→5 (palace by palace)
        palace_order = [5,6,7,8,9,1,2,3,4]
        grid = {}
        for i, palace in enumerate(palace_order):
            star = ((center_star - 5 + i) % 9) + 1
            grid[palace] = {
                "palace":    palace,
                "position":  PALACE_POSITIONS.get(palace, ""),
                "star":      star,
                "star_info": STAR_TRADING.get(star, {}),
            }
        return grid

    def _get_star_at_direction(self, grid: Dict, direction: str) -> int:
        dir_to_palace = {"N":1,"SW":2,"E":3,"SE":4,"Center":5,"NW":6,"W":7,"NE":8,"S":9}
        palace = dir_to_palace.get(direction, 5)
        return grid.get(palace, {}).get("star", 5)

    def _calc_elemental_balance(self, grid: Dict) -> Dict:
        dist = {"Wood":0,"Fire":0,"Earth":0,"Metal":0,"Water":0}
        for palace_data in grid.values():
            star  = palace_data.get("star", 5)
            elem  = STAR_TRADING.get(star, {}).get("element", "Earth")
            if elem in dist:
                dist[elem] += 1
        return dist
