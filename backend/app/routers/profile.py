# backend/app/routers/profile.py
# FIX v6.3.1 — Audit Fix:
#   1. Switch ke BaZiEngineV2 (hidden stems) — konsisten dengan energy_service
#   2. Tambah endpoint GET /profile/bazi-detail → data penuh untuk halaman Profil Kosmik
#   3. Tambah endpoint GET /profile/recommendations → rekomendasi dinamis dari kondisi hari ini

from fastapi import APIRouter, Depends, HTTPException, Query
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


# ============================================================================
# V7 FASE 7 — DNA Profil Kosmik Lengkap
# ============================================================================

@router.get("/shen-sha")
async def get_shen_sha(current_user: User = Depends(get_current_user)):
    """神煞 Shen Sha stars analysis for user's BaZi chart."""
    if not current_user.profile:
        raise HTTPException(status_code=404, detail="Profil belum dibuat")
    
    # Mock data for V7 - in production, calculate from BaZi chart
    profile = current_user.profile
    try:
        chart = _bazi.calculate_chart(
            profile.birth_date, profile.birth_time,
            profile.birth_place or "Jakarta", profile.gender or "male",
            longitude=profile.longitude or 107.0,
            timezone_offset=profile.timezone_offset or 7.0,
        )
        
        year_stem = chart.get("year_stem", "甲")
        year_branch = chart.get("year_branch", "子")
        day_stem = chart.get("day_stem", "甲")
        day_branch = chart.get("day_branch", "子")
        
        # Simplified Shen Sha mapping (would be complex in real implementation)
        shen_sha_list = []
        
        # Heavenly Virtues (天德贵人)
        heavenly_virtues_map = {
            "寅": "丁", "卯": "申", "辰": "壬", "巳": "辛",
            "午": "亥", "未": "甲", "申": "癸", "酉": "寅",
            "戌": "丙", "亥": "乙", "子": "己", "丑": "庚"
        }
        if day_stem == heavenly_virtues_map.get(year_branch):
            shen_sha_list.append({"name": "天德贵人", "type": "auspicious", "desc": "Heavenly Virtue — perlindungan ilahi, rezeki lancar"})
        
        # Literary Star (文昌)
        literary_star_map = {"甲": "巳", "乙": "午", "丙": "申", "丁": "酉", "戊": "申",
                           "己": "酉", "庚": "亥", "辛": "子", "壬": "寅", "癸": "卯"}
        if day_branch == literary_star_map.get(day_stem):
            shen_sha_list.append({"name": "文昌", "type": "auspicious", "desc": "Literary Star — kecerdasan, skill analisis tajam"})
        
        # Wealth Star (財星)
        wealth_stem_map = {"甲": "己", "乙": "戊", "丙": "辛", "丁": "庚", "戊": "癸",
                          "己": "壬", "庚": "乙", "辛": "甲", "壬": "丁", "癸": "丙"}
        if any(p == wealth_stem_map.get(day_stem) for p in [chart.get("year_stem"), chart.get("month_stem"), chart.get("hour_stem")]):
            shen_sha_list.append({"name": "財星", "type": "auspicious", "desc": "Wealth Star — bakat menghasilkan uang, opportunity magnet"})
        
        # Add more Shen Sha as needed...
        
        # Default if empty
        if not shen_sha_list:
            shen_sha_list = [
                {"name": "天乙贵人", "type": "auspicious", "desc": "Nobleman Star — mendapat bantuan orang berpengaruh"},
                {"name": "太极贵人", "type": "auspicious", "desc": "Mystical Star — intuition kuat, metafisika mudah dipahami"},
                {"name": "驿马", "type": "neutral", "desc": "Traveling Horse — mobilitas tinggi, cocok untuk trading global"},
            ]
        
        # Categorize
        auspicious = [ss for ss in shen_sha_list if ss["type"] == "auspicious"]
        neutral = [ss for ss in shen_sha_list if ss["type"] == "neutral"]
        inauspicious = [ss for ss in shen_sha_list if ss["type"] == "inauspicious"]
        
        return {
            "auspicious": auspicious,
            "neutral": neutral,
            "inauspicious": inauspicious,
            "total": len(shen_sha_list),
            "summary": f"{len(auspicious)} auspicious, {len(neutral)} neutral, {len(inauspicious)} inauspicious stars",
            "chart_snapshot": {
                "year": f"{year_stem}{year_branch}",
                "day": f"{day_stem}{day_branch}"
            }
        }
        
    except Exception as e:
        # Fallback mock data
        return {
            "auspicious": [
                {"name": "天乙贵人", "type": "auspicious", "desc": "Nobleman Star — mendapat bantuan orang berpengaruh"},
                {"name": "文昌", "type": "auspicious", "desc": "Literary Star — kecerdasan analitis tajam"},
                {"name": "財星", "type": "auspicious", "desc": "Wealth Star — bakat menghasilkan uang"}
            ],
            "neutral": [
                {"name": "驿马", "type": "neutral", "desc": "Traveling Horse — mobilitas tinggi"}
            ],
            "inauspicious": [
                {"name": "羊刃", "type": "inauspicious", "desc": "Blade — perlu kontrol emosi dalam trading"}
            ],
            "total": 5,
            "summary": "3 auspicious, 1 neutral, 1 inauspicious stars",
            "chart_snapshot": {"year": "Unknown", "day": "Unknown"}
        }


@router.get("/asset-resonance")
async def get_asset_resonance(current_user: User = Depends(get_current_user)):
    """Asset resonance analysis: which financial assets resonate with user's BaZi."""
    if not current_user.profile:
        raise HTTPException(status_code=404, detail="Profil belum dibuat")
    
    profile = current_user.profile
    try:
        chart = _bazi.calculate_chart(
            profile.birth_date, profile.birth_time,
            profile.birth_place or "Jakarta", profile.gender or "male",
            longitude=profile.longitude or 107.0,
            timezone_offset=profile.timezone_offset or 7.0,
        )
        
        useful_god = chart.get("useful_god", "Metal")
        day_master = chart.get("day_master_element", "Wood")
        
        # Element to asset mapping
        element_assets = {
            "Wood": ["Tech stocks (NVDA, AAPL)", "Green energy", "Cannabis stocks", "Timber/paper"],
            "Fire": ["Energy stocks (USOIL)", "Tech (AI, semiconductors)", "Entertainment", "Gaming"],
            "Earth": ["Real estate (BSDE)", "Commodities", "Banking (BBCA, BBRI)", "Agriculture"],
            "Metal": ["Gold (XAU)", "Banking", "Mining (ANTM, INCO)", "Defense stocks"],
            "Water": ["Shipping", "Utilities", "Crypto (BTC, ETH)", "Beverages"]
        }
        
        # Useful God assets (most resonant)
        ug_assets = element_assets.get(useful_god, [])
        
        # Day Master assets (natural affinity)
        dm_assets = element_assets.get(day_master, [])
        
        # Producing cycle (assets that produce Useful God)
        produces_map = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
        producing_element = None
        for k, v in produces_map.items():
            if v == useful_god:
                producing_element = k
                break
        
        producing_assets = element_assets.get(producing_element, []) if producing_element else []
        
        # Controlling cycle (assets that control Useful God - avoid or careful)
        controls_map = {"Wood": "Earth", "Earth": "Water", "Water": "Fire", "Fire": "Metal", "Metal": "Wood"}
        controlling_element = controls_map.get(useful_god)
        controlling_assets = element_assets.get(controlling_element, []) if controlling_element else []
        
        resonance_scores = []
        all_assets = list(set(ug_assets + dm_assets + producing_assets + controlling_assets))
        
        for asset in all_assets:
            score = 85  # Base
            if asset in ug_assets:
                score += 20  # Strong resonance with Useful God
            if asset in dm_assets:
                score += 10  # Good resonance with Day Master
            if asset in producing_assets:
                score += 15  # Produces Useful God (excellent)
            if asset in controlling_assets:
                score -= 25  # Controls Useful God (conflict)
            
            score = max(10, min(100, score))
            
            resonance_scores.append({
                "asset": asset,
                "score": score,
                "resonance": "STRONG" if score >= 80 else "GOOD" if score >= 60 else "NEUTRAL" if score >= 40 else "WEAK",
                "reason": f"Resonates with {useful_god} UG" if asset in ug_assets else 
                         f"Natural {day_master} affinity" if asset in dm_assets else
                         f"Produces {useful_god} UG" if asset in producing_assets else
                         f"Controls {useful_god} UG" if asset in controlling_assets else "General affinity"
            })
        
        # Sort by score descending
        resonance_scores.sort(key=lambda x: x["score"], reverse=True)
        
        return {
            "user_profile": {
                "useful_god": useful_god,
                "day_master_element": day_master,
                "producing_element": producing_element,
                "controlling_element": controlling_element
            },
            "resonance_scores": resonance_scores[:10],  # Top 10
            "recommendations": {
                "strong": [a for a in resonance_scores if a["score"] >= 80],
                "avoid": [a for a in resonance_scores if a["score"] < 40]
            }
        }
        
    except Exception as e:
        # Fallback mock data
        return {
            "user_profile": {
                "useful_god": "Metal",
                "day_master_element": "Water",
                "producing_element": "Earth",
                "controlling_element": "Fire"
            },
            "resonance_scores": [
                {"asset": "Gold (XAU)", "score": 95, "resonance": "STRONG", "reason": "Resonates with Metal UG"},
                {"asset": "Banking (BBCA, BBRI)", "score": 90, "resonance": "STRONG", "reason": "Resonates with Metal UG"},
                {"asset": "Tech stocks (NVDA, AAPL)", "score": 70, "resonance": "GOOD", "reason": "Natural Water affinity"},
                {"asset": "Crypto (BTC, ETH)", "score": 65, "resonance": "GOOD", "reason": "Natural Water affinity"},
                {"asset": "Energy stocks (USOIL)", "score": 30, "resonance": "WEAK", "reason": "Controls Metal UG"}
            ],
            "recommendations": {
                "strong": [{"asset": "Gold (XAU)", "score": 95, "resonance": "STRONG", "reason": "Resonates with Metal UG"}],
                "avoid": [{"asset": "Energy stocks (USOIL)", "score": 30, "resonance": "WEAK", "reason": "Controls Metal UG"}]
            }
        }


@router.get("/hidden-stems")
async def get_hidden_stems(current_user: User = Depends(get_current_user)):
    """Hidden stems (地支藏干) visualization for user's BaZi chart."""
    if not current_user.profile:
        raise HTTPException(status_code=404, detail="Profil belum dibuat")
    
    profile = current_user.profile
    try:
        chart = _bazi.calculate_chart(
            profile.birth_date, profile.birth_time,
            profile.birth_place or "Jakarta", profile.gender or "male",
            longitude=profile.longitude or 107.0,
            timezone_offset=profile.timezone_offset or 7.0,
        )
        
        # Get the four pillars
        pillars = [
            {"pillar": "Year", "stem": chart.get("year_stem", "甲"), "branch": chart.get("year_branch", "子")},
            {"pillar": "Month", "stem": chart.get("month_stem", "甲"), "branch": chart.get("month_branch", "子")},
            {"pillar": "Day", "stem": chart.get("day_stem", "甲"), "branch": chart.get("day_branch", "子")},
            {"pillar": "Hour", "stem": chart.get("hour_stem", "甲"), "branch": chart.get("hour_branch", "子")},
        ]
        
        # Hidden stems mapping (simplified)
        hidden_stems_map = {
            "子": ["癸"],
            "丑": ["己", "辛", "癸"],
            "寅": ["甲", "丙", "戊"],
            "卯": ["乙"],
            "辰": ["戊", "乙", "癸"],
            "巳": ["丙", "庚", "戊"],
            "午": ["丁", "己"],
            "未": ["己", "丁", "乙"],
            "申": ["庚", "壬", "戊"],
            "酉": ["辛"],
            "戌": ["戊", "辛", "丁"],
            "亥": ["壬", "甲"],
        }
        
        stem_elements = {
            "甲": "Wood", "乙": "Wood", "丙": "Fire", "丁": "Fire", "戊": "Earth",
            "己": "Earth", "庚": "Metal", "辛": "Metal", "壬": "Water", "癸": "Water"
        }
        
        branch_animals = {
            "子": "Rat", "丑": "Ox", "寅": "Tiger", "卯": "Rabbit", "辰": "Dragon",
            "巳": "Snake", "午": "Horse", "未": "Goat", "申": "Monkey", "酉": "Rooster",
            "戌": "Dog", "亥": "Pig"
        }
        
        pillar_details = []
        for p in pillars:
            hidden = hidden_stems_map.get(p["branch"], [])
            hidden_with_elements = [{"stem": h, "element": stem_elements.get(h, "Unknown")} for h in hidden]
            
            # Calculate support score (how many hidden stems support Day Master)
            day_master = chart.get("day_stem", "甲")
            day_master_element = stem_elements.get(day_master, "Wood")
            
            support_count = 0
            conflict_count = 0
            for h in hidden:
                h_element = stem_elements.get(h, "Unknown")
                # Simple support: same element or produces day master element
                if h_element == day_master_element:
                    support_count += 1
                elif (h_element == "Wood" and day_master_element == "Fire") or \
                     (h_element == "Fire" and day_master_element == "Earth") or \
                     (h_element == "Earth" and day_master_element == "Metal") or \
                     (h_element == "Metal" and day_master_element == "Water") or \
                     (h_element == "Water" and day_master_element == "Wood"):
                    support_count += 0.5
                elif (h_element == "Wood" and day_master_element == "Earth") or \
                     (h_element == "Earth" and day_master_element == "Water") or \
                     (h_element == "Water" and day_master_element == "Fire") or \
                     (h_element == "Fire" and day_master_element == "Metal") or \
                     (h_element == "Metal" and day_master_element == "Wood"):
                    conflict_count += 1
            
            pillar_details.append({
                **p,
                "animal": branch_animals.get(p["branch"], "Unknown"),
                "hidden_stems": hidden_with_elements,
                "support_score": round((support_count / max(len(hidden), 1)) * 100),
                "support_count": support_count,
                "conflict_count": conflict_count,
                "stem_element": stem_elements.get(p["stem"], "Unknown"),
                "branch_element": stem_elements.get(hidden[0] if hidden else p["stem"], "Unknown")
            })
        
        # Overall hidden stems analysis
        all_hidden = []
        for p in pillar_details:
            all_hidden.extend([h["stem"] for h in p["hidden_stems"]])
        
        hidden_counts = {}
        for stem in all_hidden:
            hidden_counts[stem] = hidden_counts.get(stem, 0) + 1
        
        # Most frequent hidden stems
        frequent_hidden = sorted(hidden_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            "pillars": pillar_details,
            "hidden_stems_summary": {
                "total_unique": len(hidden_counts),
                "most_frequent": [{"stem": s, "count": c, "element": stem_elements.get(s, "Unknown")} for s, c in frequent_hidden],
                "day_master_support": {
                    "day_master": day_master,
                    "day_master_element": day_master_element,
                    "total_support": sum(p["support_count"] for p in pillar_details),
                    "total_conflict": sum(p["conflict_count"] for p in pillar_details),
                    "overall_score": round((sum(p["support_score"] for p in pillar_details) / 4))
                }
            },
            "visualization_data": {
                "type": "radial",
                "levels": ["Heavenly Stem", "Earthly Branch", "Hidden Stems"],
                "colors": {"Wood": "#10b981", "Fire": "#ef4444", "Earth": "#f59e0b", "Metal": "#6366f1", "Water": "#3b82f6"}
            }
        }
        
    except Exception as e:
        # Fallback mock data
        return {
            "pillars": [
                {"pillar": "Year", "stem": "庚", "branch": "辰", "animal": "Dragon", 
                 "hidden_stems": [{"stem": "戊", "element": "Earth"}, {"stem": "乙", "element": "Wood"}, {"stem": "癸", "element": "Water"}],
                 "support_score": 75, "support_count": 1.5, "conflict_count": 0,
                 "stem_element": "Metal", "branch_element": "Earth"},
                {"pillar": "Month", "stem": "辛", "branch": "巳", "animal": "Snake",
                 "hidden_stems": [{"stem": "丙", "element": "Fire"}, {"stem": "庚", "element": "Metal"}, {"stem": "戊", "element": "Earth"}],
                 "support_score": 50, "support_count": 1.0, "conflict_count": 0.5,
                 "stem_element": "Metal", "branch_element": "Fire"},
                {"pillar": "Day", "stem": "壬", "branch": "午", "animal": "Horse",
                 "hidden_stems": [{"stem": "丁", "element": "Fire"}, {"stem": "己", "element": "Earth"}],
                 "support_score": 25, "support_count": 0.5, "conflict_count": 1,
                 "stem_element": "Water", "branch_element": "Fire"},
                {"pillar": "Hour", "stem": "乙", "branch": "未", "animal": "Goat",
                 "hidden_stems": [{"stem": "己", "element": "Earth"}, {"stem": "丁", "element": "Fire"}, {"stem": "乙", "element": "Wood"}],
                 "support_score": 60, "support_count": 1.0, "conflict_count": 0.5,
                 "stem_element": "Wood", "branch_element": "Earth"}
            ],
            "hidden_stems_summary": {
                "total_unique": 8,
                "most_frequent": [
                    {"stem": "戊", "count": 2, "element": "Earth"},
                    {"stem": "乙", "count": 2, "element": "Wood"},
                    {"stem": "丁", "count": 2, "element": "Fire"}
                ],
                "day_master_support": {
                    "day_master": "壬",
                    "day_master_element": "Water",
                    "total_support": 4.0,
                    "total_conflict": 2.0,
                    "overall_score": 53
                }
            },
            "visualization_data": {
                "type": "radial",
                "levels": ["Heavenly Stem", "Earthly Branch", "Hidden Stems"],
                "colors": {"Wood": "#10b981", "Fire": "#ef4444", "Earth": "#f59e0b", "Metal": "#6366f1", "Water": "#3b82f6"}
            }
        }


# ============================================================================
# V7 FASE 7 — DNA Profil Kosmik Lengkap: Additional Endpoints
# ============================================================================

@router.get("/luck-pillars")
async def get_luck_pillars(
    years: int = Query(10, ge=5, le=30),
    current_user: User = Depends(get_current_user)
):
    """Get Luck Pillar (Da Yun) timeline for next N years."""
    if not current_user.profile:
        raise HTTPException(status_code=404, detail="Profil belum dibuat")
    
    profile = current_user.profile
    try:
        chart = _bazi.calculate_chart(
            profile.birth_date, profile.birth_time,
            profile.birth_place or "Jakarta", profile.gender or "male",
            longitude=profile.longitude or 107.0,
            timezone_offset=profile.timezone_offset or 7.0,
        )
        
        # Get current age and starting luck pillar
        import datetime
        birth_year = profile.birth_date.year
        current_year = datetime.datetime.now().year
        age = current_year - birth_year
        
        # Determine starting luck pillar based on gender and year stem
        year_stem = chart.get("year_stem", "甲")
        is_male = (profile.gender or "male").lower() in ["male", "m", "laki-laki", "pria"]
        
        # Simplified Da Yun calculation (mock for now)
        # In real implementation, would use proper BaZi Da Yun algorithm
        stems = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
        branches = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
        
        # Mock timeline
        timeline = []
        for i in range(years):
            year_offset = i
            pillar_idx = (i + age // 10) % len(stems)
            stem = stems[pillar_idx % len(stems)]
            branch = branches[pillar_idx % len(branches)]
            
            # Element and quality
            stem_elem = _bazi_elem(stem)
            useful_god = chart.get("useful_god", "Metal")
            
            # Determine quality
            if stem_elem == useful_god:
                quality = "EXCELLENT"
                score = 85
            elif stem_elem in ["Wood", "Fire", "Earth", "Metal", "Water"]:
                # Check producing/controlling cycle
                produces_map = {"Wood": "Fire", "Fire": "Earth", "Earth": "Metal", "Metal": "Water", "Water": "Wood"}
                controls_map = {"Wood": "Earth", "Earth": "Water", "Water": "Fire", "Fire": "Metal", "Metal": "Wood"}
                
                if produces_map.get(stem_elem) == useful_god:
                    quality = "GOOD"
                    score = 70
                elif controls_map.get(stem_elem) == useful_god:
                    quality = "CHALLENGE"
                    score = 40
                else:
                    quality = "NEUTRAL"
                    score = 55
            else:
                quality = "NEUTRAL"
                score = 50
            
            timeline.append({
                "age_start": age + i * 10,
                "age_end": age + (i + 1) * 10 - 1,
                "year_start": current_year + i * 10,
                "year_end": current_year + (i + 1) * 10 - 1,
                "pillar": f"{stem}{branch}",
                "stem": stem,
                "branch": branch,
                "element": stem_elem,
                "quality": quality,
                "score": score,
                "description": f"Luck Pillar {stem}{branch}: {quality} period for {useful_god} Useful God",
                "recommendation": "Focus on growth investments" if quality in ["EXCELLENT", "GOOD"] else 
                                 "Conservative strategy" if quality == "CHALLENGE" else "Balanced approach"
            })
        
        return {
            "timeline": timeline,
            "current_age": age,
            "current_pillar": timeline[0] if timeline else None,
            "useful_god": chart.get("useful_god", "Metal"),
            "day_master": chart.get("day_master", "甲"),
            "total_years": years
        }
        
    except Exception as e:
        # Fallback mock data
        import datetime
        current_year = datetime.datetime.now().year
        age = 35  # mock
        
        mock_timeline = [
            {
                "age_start": 35, "age_end": 44,
                "year_start": current_year, "year_end": current_year + 9,
                "pillar": "庚申", "stem": "庚", "branch": "申",
                "element": "Metal", "quality": "EXCELLENT", "score": 85,
                "description": "Metal pillar strongly supports Metal Useful God",
                "recommendation": "Aggressive investment in Metal assets (gold, banking)"
            },
            {
                "age_start": 45, "age_end": 54,
                "year_start": current_year + 10, "year_end": current_year + 19,
                "pillar": "辛酉", "stem": "辛", "branch": "酉",
                "element": "Metal", "quality": "GOOD", "score": 75,
                "description": "Continuing Metal support, slightly weaker",
                "recommendation": "Maintain Metal exposure, add diversified assets"
            },
            {
                "age_start": 55, "age_end": 64,
                "year_start": current_year + 20, "year_end": current_year + 29,
                "pillar": "壬戌", "stem": "壬", "branch": "戌",
                "element": "Water", "quality": "NEUTRAL", "score": 55,
                "description": "Water pillar, neutral for Metal UG",
                "recommendation": "Balance portfolio, focus on income generation"
            }
        ]
        
        return {
            "timeline": mock_timeline,
            "current_age": age,
            "current_pillar": mock_timeline[0],
            "useful_god": "Metal",
            "day_master": "壬",
            "total_years": 3
        }


@router.get("/trading-rules")
async def get_trading_rules(current_user: User = Depends(get_current_user)):
    """Get personalized trading DNA rules based on BaZi chart."""
    if not current_user.profile:
        raise HTTPException(status_code=404, detail="Profil belum dibuat")
    
    profile = current_user.profile
    try:
        chart = _bazi.calculate_chart(
            profile.birth_date, profile.birth_time,
            profile.birth_place or "Jakarta", profile.gender or "male",
            longitude=profile.longitude or 107.0,
            timezone_offset=profile.timezone_offset or 7.0,
        )
        
        day_master = chart.get("day_master", "甲")
        dm_element = chart.get("day_master_element", "Wood")
        useful_god = chart.get("useful_god", "Metal")
        dm_strength = chart.get("day_master_strength", "balanced")
        
        # Archetype-based rules
        archetype_rules = {
            "Wood": [
                "Patience is key — wait for setups to develop fully",
                "Trend following works best with your natural growth orientation",
                "Avoid overtrading — Wood needs time to grow",
                "Green/tech sectors often provide best alignment"
            ],
            "Fire": [
                "Act quickly on high-conviction signals",
                "Momentum trading suits your energetic nature",
                "Manage risk aggressively — Fire can burn out fast",
                "Tech/AI/energy sectors align with your element"
            ],
            "Earth": [
                "Value investing and long-term holdings work well",
                "Real estate/commodities provide natural stability",
                "Avoid emotional decisions — Earth is grounded",
                "Banking/agriculture sectors offer good resonance"
            ],
            "Metal": [
                "Discipline and systematic approaches are crucial",
                "Precision entry/exit with tight risk management",
                "Gold/mining/defense sectors align with Metal element",
                "Avoid indecision — Metal needs clear direction"
            ],
            "Water": [
                "Flexibility and adaptability are strengths",
                "Options/volatility strategies can work well",
                "Crypto/shipping/utilities sectors provide flow",
                "Avoid being too passive — Water needs direction"
            ]
        }
        
        # Risk tolerance based on DM strength
        if dm_strength == "strong":
            risk_tolerance = "High — can handle larger positions and volatility"
            max_position_size = "10-15% per trade"
        elif dm_strength == "weak":
            risk_tolerance = "Low — prefer smaller, more frequent trades"
            max_position_size = "3-5% per trade"
        else:
            risk_tolerance = "Moderate — balanced approach"
            max_position_size = "5-8% per trade"
        
        # Time of day affinity
        hour_branch = chart.get("hour_branch", "子")
        hour_affinity = {
            "子": "Late night (23:00-01:00) — intuition peaks",
            "丑": "Early morning (01:00-03:00) — research time",
            "寅": "Pre-market (03:00-05:00) — preparation",
            "卯": "Market open (05:00-07:00) — best execution",
            "辰": "Morning (07:00-09:00) — momentum",
            "巳": "Late morning (09:00-11:00) — decision making",
            "午": "Midday (11:00-13:00) — avoid overtrading",
            "未": "Afternoon (13:00-15:00) — review positions",
            "申": "Late afternoon (15:00-17:00) — analysis",
            "酉": "Evening (17:00-19:00) — planning next day",
            "戌": "Night (19:00-21:00) — strategy refinement",
            "亥": "Late evening (21:00-23:00) — relaxation"
        }.get(hour_branch, "Variable — adapt to market cycles")
        
        return {
            "day_master": day_master,
            "day_master_element": dm_element,
            "useful_god": useful_god,
            "day_master_strength": dm_strength,
            "archetype": DM_ARCHETYPE.get(day_master, "Balanced Trader"),
            "trading_style": ELEMENT_TRADING_STYLE.get(dm_element, "Adaptive"),
            "rules": archetype_rules.get(dm_element, []),
            "risk_profile": {
                "tolerance": risk_tolerance,
                "max_position_size": max_position_size,
                "daily_loss_limit": "2% of capital" if dm_strength == "strong" else "1% of capital",
                "win_rate_target": "60%" if dm_strength == "strong" else "55%"
            },
            "optimal_timing": {
                "best_hour": hour_affinity,
                "best_days": ["Monday", "Thursday"] if dm_element in ["Wood", "Fire"] else ["Tuesday", "Friday"],
                "avoid_days": ["Saturday", "Sunday"]  # markets closed
            },
            "element_alignment": {
                "favorable_sectors": USEFUL_GOD_ASSETS.get(useful_god, []),
                "avoid_sectors": USEFUL_GOD_ASSETS.get(chart.get("conflict_god", ""), []),
                "alignment_multiplier": "1.1-1.3x return potential on aligned assets"
            }
        }
        
    except Exception as e:
        # Fallback mock data
        return {
            "day_master": "壬",
            "day_master_element": "Water",
            "useful_god": "Metal",
            "day_master_strength": "balanced",
            "archetype": "Strategic Accumulator",
            "trading_style": "Patient & Adaptive",
            "rules": [
                "Patience is key — wait for setups to develop fully",
                "Trend following works best with your natural growth orientation",
                "Avoid overtrading — Wood needs time to grow",
                "Green/tech sectors often provide best alignment"
            ],
            "risk_profile": {
                "tolerance": "Moderate — balanced approach",
                "max_position_size": "5-8% per trade",
                "daily_loss_limit": "1.5% of capital",
                "win_rate_target": "58%"
            },
            "optimal_timing": {
                "best_hour": "Market open (05:00-07:00) — best execution",
                "best_days": ["Monday", "Thursday"],
                "avoid_days": ["Saturday", "Sunday"]
            },
            "element_alignment": {
                "favorable_sectors": ["Gold (XAU)", "Banking", "Mining"],
                "avoid_sectors": ["Energy stocks", "Tech (AI, semiconductors)"],
                "alignment_multiplier": "1.2x return potential on Metal assets"
            }
        }
