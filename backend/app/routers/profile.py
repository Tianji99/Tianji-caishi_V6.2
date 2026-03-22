# backend/app/routers/profile.py
# FIX v6.3.1 — Audit Fix:
#   1. Switch ke BaZiEngineV2 (hidden stems) — konsisten dengan energy_service
#   2. Tambah endpoint GET /profile/bazi-detail → data penuh untuk halaman Profil Kosmik
#   3. Tambah endpoint GET /profile/recommendations → rekomendasi dinamis dari kondisi hari ini

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database  import get_db
from ..dependencies import get_current_user
from ..models.user  import User, Profile
from ..schemas.profile import ProfileCreate, ProfileUpdate, ProfileResponse
from ..engines.bazi_engine_v2  import BaZiEngineV2   # FIX: v2 bukan v1
from ..engines.qimen_engine    import QiMenEngine
from ..engines.almanac_engine  import AlmanacEngine
from ..services.energy_service import EnergyService, ELEMENT_TRADING_STYLE, DM_ARCHETYPE, USEFUL_GOD_ASSETS
from datetime import datetime

router = APIRouter(prefix="/profile", tags=["profile"])
_bazi  = BaZiEngineV2()   # FIX: v2
_qimen = QiMenEngine()
_alm   = AlmanacEngine()
_energy = EnergyService()


@router.get("/", response_model=ProfileResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    if not current_user.profile:
        raise HTTPException(status_code=404, detail="Profil belum dibuat")
    return current_user.profile


@router.post("/", response_model=ProfileResponse, status_code=201)
def create_profile(
    data: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.profile:
        raise HTTPException(status_code=400, detail="Profil sudah ada, gunakan PUT untuk update")

    profile = Profile(user_id=current_user.id, **data.model_dump(exclude_none=True))
    _fill_computed(profile)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.put("/", response_model=ProfileResponse)
def update_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.profile
    if not profile:
        raise HTTPException(status_code=404, detail="Profil belum ada")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(profile, field, value)

    _fill_computed(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/bazi-detail")
def get_bazi_detail(
    current_user: User = Depends(get_current_user),
):
    """
    Detail lengkap Ba Zi chart untuk halaman Profil Kosmik — 命盤.
    Termasuk: 4 pilar lengkap, penjelasan per pilar, Da Yun, element distribution,
    trading archetype, aset rekomendasi, dan kondisi Luck Pillar aktif.
    """
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(status_code=400, detail="Profil belum lengkap")

    try:
        birth_dt = datetime(
            profile.birth_date.year,
            profile.birth_date.month,
            profile.birth_date.day,
        )
        from datetime import time as dtime
        bt = profile.birth_time or dtime(12, 0)

        chart = _bazi.calculate_chart(
            birth_dt, bt,
            profile.birth_place or "Jakarta",
            profile.gender or "male",
            profile.longitude or 107.0,
            profile.timezone_offset or 7.0,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal kalkulasi Ba Zi: {str(e)}")

    # Buat penjelasan lengkap per pilar
    pillar_detail = {}
    BRANCH_ANIMALS_MAP = {
        "子":"Tikus 鼠","丑":"Sapi 牛","寅":"Macan 虎","卯":"Kelinci 兔",
        "辰":"Naga 龍","巳":"Ular 蛇","午":"Kuda 馬","未":"Kambing 羊",
        "申":"Monyet 猴","酉":"Ayam 雞","戌":"Anjing 狗","亥":"Babi 豬",
    }
    PILLAR_LABELS = {
        "year":  "年柱 — Pilar Tahun",
        "month": "月柱 — Pilar Bulan",
        "day":   "日柱 — Pilar Hari (Day Master)",
        "hour":  "時柱 — Pilar Jam",
    }
    PILLAR_TRADING = {
        "year":  "Energi makro & latar belakang keturunan. Siklus tren jangka panjang.",
        "month": "Energi profesional & sektor industri. Timeframe bulanan.",
        "day":   "DNA trading inti — kepribadian, toleransi risiko, gaya eksekusi.",
        "hour":  "Aset & kekayaan. Instrumen yang paling resonan secara kosmik.",
    }

    for pname, pdata in chart.get("pillars", {}).items():
        stem   = pdata.get("stem", "")
        branch = pdata.get("branch", "")
        elem   = pdata.get("element", "")
        pol    = pdata.get("polarity", "")
        hidden = pdata.get("hidden_stems", [])

        hidden_list = [
            {"stem": s, "element": _bazi_elem(s), "weight": round(w, 2)}
            for s, w in hidden
        ]

        pillar_detail[pname] = {
            "label":         PILLAR_LABELS.get(pname, pname),
            "stem":          stem,
            "branch":        branch,
            "pillar_text":   f"{stem}{branch}",
            "element":       elem,
            "polarity":      pol,
            "animal":        BRANCH_ANIMALS_MAP.get(branch, ""),
            "hidden_stems":  hidden_list,
            "trading_role":  PILLAR_TRADING.get(pname, ""),
        }

    day_master = chart.get("day_master", "")
    dm_elem    = chart.get("day_master_element", "Metal")
    useful_god = chart.get("useful_god", "Metal")
    sec_useful = chart.get("secondary_useful", "")
    dm_strength = chart.get("day_master_strength", "balanced")
    dm_score   = chart.get("dm_score", 0)

    # Luck Pillar aktif
    lp       = chart.get("luck_pillars", {})
    lp_active = {
        "stem":    lp.get("active_stem", ""),
        "branch":  lp.get("active_branch", ""),
        "element": lp.get("active_element", ""),
        "age_range": lp.get("age_range", ""),
        "quality": _lp_quality(lp.get("active_element",""), useful_god),
    }

    # Element distribution sebagai %
    elem_dist = chart.get("element_distribution", {})
    total_dist = sum(elem_dist.values()) or 1
    elem_pct = {k: round(v / total_dist * 100, 1) for k, v in elem_dist.items()}

    return {
        "day_master":         day_master,
        "day_master_element": dm_elem,
        "day_master_strength": dm_strength,
        "dm_score":           dm_score,
        "useful_god":         useful_god,
        "secondary_useful":   sec_useful,
        "conflict_god":       chart.get("conflict_god", ""),
        "kua_number":         chart.get("kua_number"),
        "kua_group":          chart.get("kua_group", ""),
        "zodiac":             chart.get("zodiac", ""),
        "shen_sha":           chart.get("shen_sha", []),
        "pillars":            pillar_detail,
        "luck_pillar_active": lp_active,
        "element_distribution": elem_dist,
        "element_pct":        elem_pct,
        "tst_correction_minutes": chart.get("tst_correction_minutes", 0),
        "trading_archetype":  DM_ARCHETYPE.get(day_master, ""),
        "trading_style":      ELEMENT_TRADING_STYLE.get(dm_elem, ""),
        "recommended_assets": USEFUL_GOD_ASSETS.get(useful_god, []),
        "secondary_assets":   USEFUL_GOD_ASSETS.get(sec_useful, []) if sec_useful else [],
    }


@router.get("/recommendations")
def get_recommendations(
    current_user: User = Depends(get_current_user),
):
    """
    Rekomendasi DINAMIS berdasarkan kondisi hari ini + Ba Zi user.
    FIX: Sebelumnya hardcoded ELEMENT_ASSETS di frontend.
    Sekarang: Personal score + Qi Men gate + almanac → rekomendasi yang berubah setiap hari.
    """
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(status_code=400, detail="Profil belum lengkap")

    now = datetime.now()

    # Hitung energi hari ini
    try:
        energy_result = _energy.calculate_full_energy(profile, now)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal kalkulasi energi: {str(e)}")

    score      = energy_result["consensus_score"]
    signal     = energy_result["signal"]
    veto       = energy_result["veto"]
    useful_god = energy_result["metadata"]["useful_god"]
    day_master = energy_result["metadata"]["day_master"]
    qimen      = energy_result["engines"]["qimen"]["chart"]
    fibo       = energy_result.get("fibonacci_zone", {})
    gate       = qimen.get("gate", "景門")

    # Aset primer dan sekunder berdasarkan useful_god
    primary_assets   = USEFUL_GOD_ASSETS.get(useful_god, [])
    secondary_assets = []
    PRODUCES = {"Wood":"Fire","Fire":"Earth","Earth":"Metal","Metal":"Water","Water":"Wood"}
    sec_elem = PRODUCES.get(useful_god, "")
    if sec_elem:
        secondary_assets = USEFUL_GOD_ASSETS.get(sec_elem, [])

    # Filter berdasarkan kondisi hari ini
    if veto["is_vetoed"]:
        action = "HOLD — hari veto aktif. Tahan posisi, tidak ada entry baru."
        priority_assets = []
        avoid_assets    = primary_assets
    elif score >= 70:
        action = f"BUY — energi tinggi ({score}/100). Fokus ke aset {useful_god}."
        priority_assets = primary_assets[:3]
        avoid_assets    = []
    elif score >= 50:
        action = f"SELECTIVE — energi sedang ({score}/100). Entry selektif dengan konfirmasi."
        priority_assets = primary_assets[:2]
        avoid_assets    = []
    else:
        action = f"CAUTION — energi rendah ({score}/100). Kurangi posisi."
        priority_assets = []
        avoid_assets    = primary_assets

    return {
        "date":             now.strftime("%Y-%m-%d"),
        "score":            score,
        "signal":           signal,
        "veto":             veto,
        "gate":             gate,
        "fibonacci_zone":   fibo.get("zone", ""),
        "useful_god":       useful_god,
        "day_master":       day_master,
        "trading_style":    ELEMENT_TRADING_STYLE.get(
            energy_result["metadata"].get("day_master_element", "Metal"), ""),
        "action":           action,
        "priority_assets":  priority_assets,
        "secondary_assets": secondary_assets[:2],
        "avoid_today":      avoid_assets,
        "best_windows":     qimen.get("best_windows", []),
        "asset_alignment":  energy_result.get("asset_alignment", {}),
        "updated_at":       now.isoformat(),
    }


# ── Helpers ───────────────────────────────────────────────────────
def _fill_computed(profile: Profile):
    """Hitung dan simpan kua_number, useful_god, dll dari Ba Zi v2."""
    if not profile.birth_date:
        return
    try:
        from datetime import time as dtime
        birth_dt = datetime(
            profile.birth_date.year,
            profile.birth_date.month,
            profile.birth_date.day,
        )
        bt = profile.birth_time or dtime(12, 0)
        chart = _bazi.calculate_chart(
            birth_dt, bt,
            profile.birth_place or "",
            profile.gender or "male",
            profile.longitude or 107.0,
            profile.timezone_offset or 7.0,
        )
        profile.kua_number         = chart.get("kua_number")
        profile.useful_god         = chart.get("useful_god")
        profile.day_master         = chart.get("day_master")
        profile.day_master_element = chart.get("day_master_element")
        profile.zodiac             = chart.get("zodiac")
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"_fill_computed error: {e}", exc_info=True)


def _bazi_elem(stem: str) -> str:
    STEM_ELEMENTS = {
        "甲":"Wood","乙":"Wood","丙":"Fire","丁":"Fire","戊":"Earth",
        "己":"Earth","庚":"Metal","辛":"Metal","壬":"Water","癸":"Water"
    }
    return STEM_ELEMENTS.get(stem, "?")


def _lp_quality(lp_elem: str, useful_god: str) -> str:
    PRODUCES = {"Wood":"Fire","Fire":"Earth","Earth":"Metal","Metal":"Water","Water":"Wood"}
    if lp_elem == useful_god:
        return "🌟 Excellent — Da Yun selaras penuh"
    elif PRODUCES.get(lp_elem) == useful_god:
        return "✅ Baik — Da Yun mendukung Useful God"
    else:
        return "⚠️ Challenging — Da Yun kurang mendukung, ekstra hati-hati"
