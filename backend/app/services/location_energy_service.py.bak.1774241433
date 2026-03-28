# backend/app/services/location_energy_service.py
# ============================================================
# Location Energy Service v6.3 — 地 Di (Earth/Location) Layer
#
# Melengkapi sistem TianJi dari 2 dimensi (天Tian + 人Ren)
# menjadi 3 dimensi penuh: 天Tian + 地Di + 人Ren
#
# Dua sistem metafisika yang digunakan:
# 1. Feng Shui Xuan Kong (玄空風水) — Flying Stars per koordinat
# 2. Qi Men Chu Xing (奇門出行) — Directional gate dari bearing GPS
#
# Input  : lat, lon (float), date (datetime), qimen_ju (int)
# Output : LocationEnergyResult dengan score 0-100 + detail
# ============================================================

import math
import logging
from datetime import datetime
from typing import Optional, Dict, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


# ── Xuan Kong Flying Stars Data ─────────────────────────────

# Annual flying star lookup: {year: center_star}
# Star di center menentukan distribusi ke 8 palace via Lo Shu
ANNUAL_CENTER_STAR: Dict[int, int] = {
    2020: 7, 2021: 6, 2022: 5, 2023: 4, 2024: 3,
    2025: 2, 2026: 1, 2027: 9, 2028: 8, 2029: 7,
    2030: 6, 2031: 5, 2032: 4, 2033: 3, 2034: 2,
}

# Monthly center star: {month: offset dari annual center}
# (Additive mod 9 dari center annual)
MONTHLY_STAR_OFFSETS = {1:8, 2:7, 3:6, 4:5, 5:4, 6:3, 7:2, 8:1, 9:9, 10:8, 11:7, 12:6}

# Lo Shu palace sequence (direction → palace number)
# Standard: S=9, SW=2, W=7, NW=6, N=1, NE=8, E=3, SE=4, Center=5
LO_SHU_PALACE_BY_DIR = {
    "S": 9, "SW": 2, "W": 7, "NW": 6,
    "N": 1, "NE": 8, "E": 3, "SE": 4, "C": 5
}

# Flying star placement from center using Lo Shu offset pattern
# Given center_star C, palace P gets star: (C + LO_SHU_OFFSET[P] - 1) % 9 + 1
LO_SHU_OFFSETS = {
    "N": 0, "NE": 7, "E": 2, "SE": 3,
    "S": 4, "SW": 5, "W": 6, "NW": 1, "C": 8
}

# Star quality untuk trading (0-100)
STAR_QUALITY: Dict[int, int] = {
    1: 65,  # White Water — Financial, ok
    2: 20,  # Black Earth — Sickness/loss, bad
    3: 45,  # Jade Wood — Conflict, caution
    4: 60,  # Green Wood — Romance/arts, neutral-ok
    5: 10,  # Yellow Earth — MOST inauspicious, avoid
    6: 75,  # White Metal — Authority/wealth, good
    7: 50,  # Red Metal — Robbery risk, caution
    8: 95,  # White Earth — BEST wealth star, excellent
    9: 85,  # Purple Fire — Fame/success, very good
}

STAR_LABELS: Dict[int, str] = {
    1: "一白水星 Yi Bai Shui",   2: "二黒土星 Er Hei Tu",
    3: "三碧木星 San Bi Mu",     4: "四緑木星 Si Lu Mu",
    5: "五黄土星 Wu Huang Tu",   6: "六白金星 Liu Bai Jin",
    7: "七赤金星 Qi Chi Jin",    8: "八白土星 Ba Bai Tu",
    9: "九紫火星 Jiu Zi Huo",
}

# ── Qi Men Gate Data ─────────────────────────────────────────

# Eight gates placed in 8 directions, rotated per Ju
# Base gate assignment (Yang Dun Ju 1): direction → gate
QIMEN_BASE_GATES = {
    "N":  "休門 Xiu Men",    "NE": "生門 Sheng Men",
    "E":  "傷門 Shang Men",  "SE": "杜門 Du Men",
    "S":  "景門 Jing Men",   "SW": "死門 Si Men",
    "W":  "驚門 Jing2 Men",  "NW": "開門 Kai Men",
}

# Gate quality for travel/movement (Chu Xing)
GATE_TRAVEL_QUALITY: Dict[str, int] = {
    "生門 Sheng Men":  90,  # Creation, best for new ventures
    "開門 Kai Men":    85,  # Opening, opportunities
    "休門 Xiu Men":    70,  # Rest, maintenance ok
    "景門 Jing Men":   60,  # Observation, cautious proceed
    "傷門 Shang Men":  40,  # Injury, reduce activity
    "杜門 Du Men":     35,  # Blocking, avoid if possible
    "驚門 Jing2 Men":  25,  # Shock/alarm, unstable
    "死門 Si Men":     10,  # Death, strongly avoid
}

# Ju rotation offset for gates (simplified: each Ju shifts gates by 1 direction)
JU_GATE_ROTATION: Dict[int, int] = {
    1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7, 9: 0
}

# Directions as bearings (degrees)
DIRECTION_BEARINGS = {
    "N": (337.5, 22.5), "NE": (22.5, 67.5), "E": (67.5, 112.5),
    "SE": (112.5, 157.5), "S": (157.5, 202.5), "SW": (202.5, 247.5),
    "W": (247.5, 292.5), "NW": (292.5, 337.5),
}


# ── Data Classes ─────────────────────────────────────────────

@dataclass
class XuanKongResult:
    palace_direction: str
    annual_star: int
    monthly_star: int
    annual_star_label: str
    monthly_star_label: str
    annual_quality: int       # 0-100
    monthly_quality: int      # 0-100
    combined_quality: int     # 0-100 weighted
    recommendation: str
    is_auspicious: bool


@dataclass
class QiMenDirectionResult:
    bearing: float            # degrees from reference to current location
    direction: str            # N, NE, E, SE, S, SW, W, NW
    gate_name: str
    gate_quality: int         # 0-100
    is_favorable: bool
    recommendation: str


@dataclass
class LocationEnergyResult:
    lat: float
    lon: float
    location_score: int       # 0-100 final combined
    xuan_kong: XuanKongResult
    qimen_direction: QiMenDirectionResult
    location_modifier: float  # multiplier for personal score (0.92-1.08)
    location_bonus: int       # additive points to personal score (-7 to +7)
    description: str
    warning: Optional[str] = None


# ── Core Service ─────────────────────────────────────────────

class LocationEnergyService:
    """
    Menghitung location energy score berdasarkan dua sistem:
    1. Xuan Kong Flying Stars (玄空飛星) — palace berdasarkan posisi GPS
    2. Qi Men Chu Xing (奇門出行) — gate berdasarkan arah dari titik referensi

    Bobot default: Xuan Kong 60% + Qi Men Direction 40%
    Kontribusi ke Personal Score: 7% (dapat dikonfigurasi)
    """

    # Titik referensi default = pusat geografis Indonesia (approx Kalimantan Tengah)
    DEFAULT_REF_LAT = -2.5
    DEFAULT_REF_LON = 118.0

    def __init__(
        self,
        ref_lat: float = DEFAULT_REF_LAT,
        ref_lon: float = DEFAULT_REF_LON,
        xk_weight: float = 0.60,
        qm_weight: float = 0.40,
        location_contribution: float = 0.07,  # 7% of personal score
    ):
        self.ref_lat = ref_lat
        self.ref_lon = ref_lon
        self.xk_weight = xk_weight
        self.qm_weight = qm_weight
        self.location_contribution = location_contribution

    def calculate(
        self,
        lat: float,
        lon: float,
        date: Optional[datetime] = None,
        qimen_ju: int = 1,
    ) -> LocationEnergyResult:
        """
        Hitung location energy untuk koordinat GPS tertentu.

        Args:
            lat: Latitude user saat ini
            lon: Longitude user saat ini
            date: Tanggal kalkulasi (default: sekarang)
            qimen_ju: Nomor Ju Qi Men aktif (1-9, dari QiMen engine)

        Returns:
            LocationEnergyResult dengan semua detail
        """
        if date is None:
            date = datetime.now()

        # 1. Hitung bearing dari referensi ke posisi user
        bearing = self._calc_bearing(self.ref_lat, self.ref_lon, lat, lon)
        direction = self._bearing_to_direction(bearing)

        # 2. Xuan Kong calculation
        xk = self._calc_xuan_kong(direction, date)

        # 3. Qi Men directional calculation
        qm = self._calc_qimen_direction(bearing, direction, qimen_ju)

        # 4. Combined location score
        location_score = round(xk.combined_quality * self.xk_weight +
                               qm.gate_quality * self.qm_weight)

        # 5. Calculate modifier for personal score
        # Score 50 = neutral (modifier 1.0), 100 = +8%, 0 = -7%
        modifier = 1.0 + (location_score - 50) / 50 * 0.075
        bonus = round((location_score - 50) / 50 * 7)  # -7 to +7 points

        # 6. Build description
        desc = self._build_description(location_score, xk, qm, direction)

        # 7. Warning for inauspicious locations
        warning = None
        if xk.annual_star == 5:
            warning = "Lokasi saat ini berada di palace 五黄土星 (Star 5) tahun ini — paling tidak menguntungkan. Pertimbangkan untuk berpindah arah jika memungkinkan."
        elif xk.annual_star == 2:
            warning = "Palace 二黒土星 (Star 2) — energi sickness star. Ekstra hati-hati dalam pengambilan keputusan finansial dari lokasi ini."
        elif qm.gate_name == "死門 Si Men":
            warning = "Arah perjalanan/lokasi Anda memasuki gate 死門 (Death Gate). Tunda keputusan besar jika memungkinkan."

        return LocationEnergyResult(
            lat=lat, lon=lon,
            location_score=location_score,
            xuan_kong=xk,
            qimen_direction=qm,
            location_modifier=round(modifier, 4),
            location_bonus=bonus,
            description=desc,
            warning=warning,
        )

    def apply_to_personal_score(
        self,
        personal_score: int,
        location_result: LocationEnergyResult,
    ) -> int:
        """
        Terapkan location bonus ke personal score.
        Formula: new_score = personal * (1 - contribution) + location * contribution
        Contribution default 7%: personal berkontribusi 93%, location 7%
        """
        adjusted = round(
            personal_score * (1 - self.location_contribution) +
            location_result.location_score * self.location_contribution
        )
        return max(0, min(100, adjusted))

    # ── Private Methods ───────────────────────────────────────

    def _calc_bearing(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Hitung bearing (azimuth) dari titik 1 ke titik 2 dalam derajat (0-360)."""
        lat1_r = math.radians(lat1)
        lat2_r = math.radians(lat2)
        dlon_r = math.radians(lon2 - lon1)

        x = math.sin(dlon_r) * math.cos(lat2_r)
        y = (math.cos(lat1_r) * math.sin(lat2_r) -
             math.sin(lat1_r) * math.cos(lat2_r) * math.cos(dlon_r))

        bearing = math.degrees(math.atan2(x, y))
        return (bearing + 360) % 360

    def _bearing_to_direction(self, bearing: float) -> str:
        """Konversi bearing ke arah kompas 8 titik."""
        dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        idx = round(bearing / 45) % 8
        return dirs[idx]

    def _calc_xuan_kong(self, direction: str, date: datetime) -> XuanKongResult:
        """Hitung Xuan Kong Flying Stars untuk direction dan tanggal."""
        year = date.year
        month = date.month

        # Annual center star
        annual_center = ANNUAL_CENTER_STAR.get(year, 5)

        # Monthly center star: annual_center + monthly offset (mod 9)
        monthly_offset = MONTHLY_STAR_OFFSETS.get(month, 8)
        monthly_center = ((annual_center + monthly_offset - 2) % 9) + 1

        # Star at user's palace using Lo Shu distribution
        dir_offset = LO_SHU_OFFSETS.get(direction, 0)

        annual_star = ((annual_center + dir_offset - 1) % 9) + 1
        monthly_star = ((monthly_center + dir_offset - 1) % 9) + 1

        annual_q = STAR_QUALITY.get(annual_star, 50)
        monthly_q = STAR_QUALITY.get(monthly_star, 50)

        # Annual 70%, monthly 30%
        combined = round(annual_q * 0.70 + monthly_q * 0.30)

        is_auspicious = combined >= 65

        rec_map = {
            True: "Palace ini mendukung aktivitas finansial. Flying star favorable untuk trading.",
            False: "Palace ini kurang kondusif. Pertimbangkan pindah lokasi atau tambah proteksi."
        }

        return XuanKongResult(
            palace_direction=direction,
            annual_star=annual_star,
            monthly_star=monthly_star,
            annual_star_label=STAR_LABELS.get(annual_star, f"Star {annual_star}"),
            monthly_star_label=STAR_LABELS.get(monthly_star, f"Star {monthly_star}"),
            annual_quality=annual_q,
            monthly_quality=monthly_q,
            combined_quality=combined,
            recommendation=rec_map[is_auspicious],
            is_auspicious=is_auspicious,
        )

    def _calc_qimen_direction(
        self, bearing: float, direction: str, qimen_ju: int
    ) -> QiMenDirectionResult:
        """Hitung Qi Men gate berdasarkan arah perjalanan/lokasi."""
        # Rotate gates berdasarkan Ju number
        dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        base_gates = list(QIMEN_BASE_GATES.values())
        rotation = JU_GATE_ROTATION.get(qimen_ju, 0)

        # Build rotated gate map
        rotated_gates = {}
        for i, d in enumerate(dirs):
            gate_idx = (i + rotation) % 8
            rotated_gates[d] = base_gates[gate_idx]

        gate_name = rotated_gates.get(direction, "休門 Xiu Men")
        quality = GATE_TRAVEL_QUALITY.get(gate_name, 50)
        is_favorable = quality >= 65

        if is_favorable:
            rec = f"Arah {direction} ({gate_name}): kondusif untuk bergerak dan mengambil keputusan."
        else:
            rec = f"Arah {direction} ({gate_name}): kurang kondusif. Tunda aksi besar jika bisa."

        return QiMenDirectionResult(
            bearing=round(bearing, 1),
            direction=direction,
            gate_name=gate_name,
            gate_quality=quality,
            is_favorable=is_favorable,
            recommendation=rec,
        )

    def _build_description(
        self,
        score: int,
        xk: XuanKongResult,
        qm: QiMenDirectionResult,
        direction: str,
    ) -> str:
        if score >= 80:
            strength = "sangat menguntungkan"
        elif score >= 65:
            strength = "mendukung"
        elif score >= 50:
            strength = "netral"
        elif score >= 35:
            strength = "kurang kondusif"
        else:
            strength = "tidak menguntungkan"

        return (
            f"Energi lokasi {strength} (score {score}/100). "
            f"Palace {direction}: {xk.annual_star_label} (annual), {xk.monthly_star_label} (monthly). "
            f"Arah dari pusat: {qm.gate_name}."
        )


# ── Factory ───────────────────────────────────────────────────

_location_service: Optional[LocationEnergyService] = None


def get_location_service(
    ref_lat: float = LocationEnergyService.DEFAULT_REF_LAT,
    ref_lon: float = LocationEnergyService.DEFAULT_REF_LON,
) -> LocationEnergyService:
    """Singleton factory — gunakan ref_lat/lon dari settings jika tersedia."""
    global _location_service
    if _location_service is None:
        _location_service = LocationEnergyService(ref_lat=ref_lat, ref_lon=ref_lon)
    return _location_service


# ── Utility: parse GPS from request ──────────────────────────

def parse_gps_from_request(lat: Optional[float], lon: Optional[float]) -> Tuple[Optional[float], Optional[float]]:
    """
    Validasi dan sanitize input GPS dari frontend.
    Returns (lat, lon) atau (None, None) jika tidak valid.
    """
    try:
        if lat is None or lon is None:
            return None, None
        lat_f = float(lat)
        lon_f = float(lon)
        if not (-90 <= lat_f <= 90) or not (-180 <= lon_f <= 180):
            return None, None
        return lat_f, lon_f
    except (ValueError, TypeError):
        return None, None
