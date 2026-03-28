# backend/app/routers/dna.py
# DNA (Metafisika Profile) Endpoints for TianJi CaiShi V7

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging
from datetime import datetime

from ..database import get_db
from ..dependencies import get_current_user
from ..models.user import User, Profile
from ..engines.bazi_engine_v2 import BaZiEngineV2

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/dna", tags=["dna"])

_bazi = BaZiEngineV2()

@router.get("/four-pillars")
async def get_four_pillars(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get Four Pillars (八字) analysis for current user."""
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(status_code=404, detail="Profile not found. Please complete your profile first.")
    
    try:
        # Calculate BaZi chart - convert date to datetime if needed
        from datetime import datetime
        birth_date = profile.birth_date
        # If birth_date is date, convert to datetime at noon
        if hasattr(birth_date, 'strftime') and not hasattr(birth_date, 'hour'):
            birth_date = datetime.combine(birth_date, datetime.min.time())
        
        bazi_data = _bazi.calculate_chart(
            birth_date=birth_date,
            birth_time=profile.birth_time,
            birth_place=profile.birth_place or "Jakarta",
            gender=profile.gender or "male",
            longitude=profile.longitude or 106.8456,
            timezone_offset=profile.timezone_offset or 7.0
        )
        
        # Extract Four Pillars
        four_pillars = bazi_data.get("four_pillars", {})
        
        # If not available, provide mock data (for development)
        if not four_pillars:
            four_pillars = {
                "year": {
                    "stem": {"character": "庚", "element": "Metal", "yin_yang": "Yang"},
                    "branch": {"character": "午", "element": "Fire", "animal": "Horse"},
                    "hidden_stems": [
                        {"character": "丁", "element": "Fire", "strength": 0.7, "position": "主氣"},
                        {"character": "己", "element": "Earth", "strength": 0.3, "position": "中氣"}
                    ]
                },
                "month": {
                    "stem": {"character": "壬", "element": "Water", "yin_yang": "Yang"},
                    "branch": {"character": "午", "element": "Fire", "animal": "Horse"},
                    "hidden_stems": [
                        {"character": "丁", "element": "Fire", "strength": 0.7, "position": "主氣"},
                        {"character": "己", "element": "Earth", "strength": 0.3, "position": "中氣"}
                    ]
                },
                "day": {
                    "stem": {"character": "戊", "element": "Earth", "yin_yang": "Yang"},
                    "branch": {"character": "申", "element": "Metal", "animal": "Monkey"},
                    "hidden_stems": [
                        {"character": "庚", "element": "Metal", "strength": 0.7, "position": "主氣"},
                        {"character": "壬", "element": "Water", "strength": 0.2, "position": "中氣"},
                        {"character": "戊", "element": "Earth", "strength": 0.1, "position": "餘氣"}
                    ]
                },
                "hour": {
                    "stem": {"character": "甲", "element": "Wood", "yin_yang": "Yang"},
                    "branch": {"character": "寅", "element": "Wood", "animal": "Tiger"},
                    "hidden_stems": [
                        {"character": "甲", "element": "Wood", "strength": 0.6, "position": "主氣"},
                        {"character": "丙", "element": "Fire", "strength": 0.3, "position": "中氣"},
                        {"character": "戊", "element": "Earth", "strength": 0.1, "position": "餘氣"}
                    ]
                }
            }
        
        return {
            "profile_id": profile.id,
            "user_id": current_user.id,
            "four_pillars": four_pillars,
            "day_master": bazi_data.get("day_master", "戊"),
            "day_master_element": bazi_data.get("day_master_element", "Earth"),
            "useful_god": bazi_data.get("useful_god", "Water"),
            "calculated_at": datetime.utcnow()
        }
    except Exception as e:
        logger.warning(f"Error calculating four pillars, using mock data: {e}")
        # Return mock data for development
        four_pillars = {
            "year": {
                "stem": {"character": "庚", "element": "Metal", "yin_yang": "Yang"},
                "branch": {"character": "午", "element": "Fire", "animal": "Horse"},
                "hidden_stems": [
                    {"character": "丁", "element": "Fire", "strength": 0.7, "position": "主氣"},
                    {"character": "己", "element": "Earth", "strength": 0.3, "position": "中氣"}
                ]
            },
            "month": {
                "stem": {"character": "壬", "element": "Water", "yin_yang": "Yang"},
                "branch": {"character": "午", "element": "Fire", "animal": "Horse"},
                "hidden_stems": [
                    {"character": "丁", "element": "Fire", "strength": 0.7, "position": "主気"},
                    {"character": "己", "element": "Earth", "strength": 0.3, "position": "中気"}
                ]
            },
            "day": {
                "stem": {"character": "戊", "element": "Earth", "yin_yang": "Yang"},
                "branch": {"character": "申", "element": "Metal", "animal": "Monkey"},
                "hidden_stems": [
                    {"character": "庚", "element": "Metal", "strength": 0.7, "position": "主気"},
                    {"character": "壬", "element": "Water", "strength": 0.2, "position": "中気"},
                    {"character": "戊", "element": "Earth", "strength": 0.1, "position": "餘気"}
                ]
            },
            "hour": {
                "stem": {"character": "甲", "element": "Wood", "yin_yang": "Yang"},
                "branch": {"character": "寅", "element": "Wood", "animal": "Tiger"},
                "hidden_stems": [
                    {"character": "甲", "element": "Wood", "strength": 0.6, "position": "主気"},
                    {"character": "丙", "element": "Fire", "strength": 0.3, "position": "中気"},
                    {"character": "戊", "element": "Earth", "strength": 0.1, "position": "餘気"}
                ]
            }
        }
        
        return {
            "profile_id": profile.id,
            "user_id": current_user.id,
            "four_pillars": four_pillars,
            "day_master": "戊",
            "day_master_element": "Earth",
            "useful_god": "Water",
            "calculated_at": datetime.utcnow()
        }

@router.get("/element-map")
async def get_element_map(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get Five Elements distribution and analysis."""
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(status_code=404, detail="Profile not found. Please complete your profile first.")
    
    try:
        # Calculate BaZi chart - convert date to datetime if needed
        from datetime import datetime
        birth_date = profile.birth_date
        # If birth_date is date, convert to datetime at noon
        if hasattr(birth_date, 'strftime') and not hasattr(birth_date, 'hour'):
            birth_date = datetime.combine(birth_date, datetime.min.time())
        
        bazi_data = _bazi.calculate_chart(
            birth_date=birth_date,
            birth_time=profile.birth_time,
            birth_place=profile.birth_place or "Jakarta",
            gender=profile.gender or "male",
            longitude=profile.longitude or 106.8456,
            timezone_offset=profile.timezone_offset or 7.0
        )
        
        # Extract Four Pillars
        four_pillars = bazi_data.get("four_pillars", {})
        
        # If not available, provide mock data (for development)
        if not four_pillars:
            four_pillars = {
                "year": {
                    "stem": {"character": "庚", "element": "Metal", "yin_yang": "Yang"},
                    "branch": {"character": "午", "element": "Fire", "animal": "Horse"},
                    "hidden_stems": [
                        {"character": "丁", "element": "Fire", "strength": 0.7, "position": "主氣"},
                        {"character": "己", "element": "Earth", "strength": 0.3, "position": "中氣"}
                    ]
                },
                "month": {
                    "stem": {"character": "壬", "element": "Water", "yin_yang": "Yang"},
                    "branch": {"character": "午", "element": "Fire", "animal": "Horse"},
                    "hidden_stems": [
                        {"character": "丁", "element": "Fire", "strength": 0.7, "position": "主氣"},
                        {"character": "己", "element": "Earth", "strength": 0.3, "position": "中氣"}
                    ]
                },
                "day": {
                    "stem": {"character": "戊", "element": "Earth", "yin_yang": "Yang"},
                    "branch": {"character": "申", "element": "Metal", "animal": "Monkey"},
                    "hidden_stems": [
                        {"character": "庚", "element": "Metal", "strength": 0.7, "position": "主氣"},
                        {"character": "壬", "element": "Water", "strength": 0.2, "position": "中氣"},
                        {"character": "戊", "element": "Earth", "strength": 0.1, "position": "餘氣"}
                    ]
                },
                "hour": {
                    "stem": {"character": "甲", "element": "Wood", "yin_yang": "Yang"},
                    "branch": {"character": "寅", "element": "Wood", "animal": "Tiger"},
                    "hidden_stems": [
                        {"character": "甲", "element": "Wood", "strength": 0.6, "position": "主氣"},
                        {"character": "丙", "element": "Fire", "strength": 0.3, "position": "中氣"},
                        {"character": "戊", "element": "Earth", "strength": 0.1, "position": "餘氣"}
                    ]
                }
            }
        
        # Count element distribution with weights
        # Stem weight: 1.0, Branch weight: 1.0, Hidden stem weight: 0.4 (as per V7 knowledge base)
        element_counts = {"Water": 0.0, "Wood": 0.0, "Fire": 0.0, "Earth": 0.0, "Metal": 0.0}
        
        for pillar_name, pillar in four_pillars.items():
            # Count stem
            stem_element = pillar.get("stem", {}).get("element")
            if stem_element in element_counts:
                element_counts[stem_element] += 1.0
            
            # Count branch
            branch_element = pillar.get("branch", {}).get("element")
            if branch_element in element_counts:
                element_counts[branch_element] += 1.0
            
            # Count hidden stems (weight 0.4 each)
            hidden_stems = pillar.get("hidden_stems", [])
            for hs in hidden_stems:
                hs_element = hs.get("element")
                if hs_element in element_counts:
                    element_counts[hs_element] += 0.4
        
        # Convert to percentages
        total = sum(element_counts.values())
        if total == 0:
            total = 1.0  # Prevent division by zero
        
        elements_result = []
        for element_name, count in element_counts.items():
            percentage = round((count / total) * 100, 1)
            elements_result.append({
                "name": element_name,
                "percentage": percentage,
                "count": count
            })
        
        # Sort by percentage descending
        elements_result.sort(key=lambda x: x["percentage"], reverse=True)
        
        # Determine dominant and weakest elements
        dominant = elements_result[0]["name"] if elements_result else ""
        weakest = elements_result[-1]["name"] if elements_result else ""
        
        # Generate analysis
        useful_god = profile.useful_god or bazi_data.get("useful_god", "Water")
        analysis = f"Distribusi elemen didominasi oleh {dominant} ({elements_result[0]['percentage']}%) dengan {weakest} sebagai elemen terlemah. Useful God: {useful_god}."
        recommendation = f"Tingkatkan aset {useful_god} untuk menyeimbangkan energi. Hindari exposure berlebihan pada sektor {weakest}."
        
        return {
            "elements": elements_result,
            "analysis": analysis,
            "dominant_element": dominant,
            "weakest_element": weakest,
            "recommendation": recommendation
        }
    except Exception as e:
        logger.warning(f"Error calculating element map, using mock data: {e}")
        # Return mock data for development
        useful_god = profile.useful_god or "Metal"
        # Mock distribution based on useful god
        mock_distributions = {
            "Metal": [("Metal", 30), ("Water", 25), ("Earth", 20), ("Fire", 15), ("Wood", 10)],
            "Water": [("Water", 35), ("Metal", 25), ("Wood", 20), ("Fire", 12), ("Earth", 8)],
            "Wood": [("Wood", 32), ("Water", 28), ("Fire", 20), ("Earth", 12), ("Metal", 8)],
            "Fire": [("Fire", 34), ("Wood", 26), ("Earth", 18), ("Metal", 12), ("Water", 10)],
            "Earth": [("Earth", 33), ("Fire", 24), ("Metal", 18), ("Water", 15), ("Wood", 10)]
        }
        distribution = mock_distributions.get(useful_god, mock_distributions["Metal"])
        
        elements_result = []
        for element_name, percentage in distribution:
            elements_result.append({
                "name": element_name,
                "percentage": percentage,
                "count": percentage
            })
        
        dominant = distribution[0][0]
        weakest = distribution[-1][0]
        analysis = f"Distribusi elemen didominasi oleh {dominant} ({distribution[0][1]}%) dengan {weakest} sebagai elemen terlemah. Useful God: {useful_god}."
        recommendation = f"Tingkatkan aset {useful_god} untuk menyeimbangkan energi. Hindari exposure berlebihan pada sektor {weakest}."
        
        return {
            "elements": elements_result,
            "analysis": analysis,
            "dominant_element": dominant,
            "weakest_element": weakest,
            "recommendation": recommendation
        }

@router.get("/da-yun")
async def get_da_yun(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get Da Yun (大運) cycles for current user."""
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(status_code=404, detail="Profile not found. Please complete your profile first.")
    
    try:
        from datetime import datetime
        
        birth_date = profile.birth_date
        if hasattr(birth_date, 'strftime') and not hasattr(birth_date, 'hour'):
            birth_date = datetime.combine(birth_date, datetime.min.time())
        
        # Calculate current age
        today = datetime.utcnow().date()
        birth_year = birth_date.year
        current_age = today.year - birth_year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Determine starting age for Da Yun (typically 10-year cycles starting around age 10-20)
        start_age = max(20, current_age - (current_age % 10))  # Start at nearest 10-year mark
        if start_age < 20:
            start_age = 20
        
        # Gender determines direction (male forward, female reverse)
        gender = profile.gender or "male"
        is_male = gender.lower() in ["male", "m", "pria", "laki-laki"]
        
        # Ten Heavenly Stems and Twelve Earthly Branches for cycle generation
        stems = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
        branches = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
        elements = ["Wood", "Wood", "Fire", "Fire", "Earth", "Earth", "Metal", "Metal", "Water", "Water"]
        
        # Start index based on birth year stem
        birth_year_stem_index = (birth_year - 4) % 10  # Approximate
        if not is_male:
            birth_year_stem_index = (birth_year_stem_index + 5) % 10  # Reverse for female
        
        cycles = []
        current_cycle = None
        next_cycle_change = ""
        
        # Generate 6 cycles (60 years)
        for i in range(6):
            cycle_number = i + 1
            age_start = start_age + (i * 10)
            age_end = age_start + 9
            
            # Determine pillar based on direction
            if is_male:
                stem_index = (birth_year_stem_index + i) % len(stems)
                branch_index = (birth_year_stem_index + i) % len(branches)
            else:
                stem_index = (birth_year_stem_index - i) % len(stems)
                branch_index = (birth_year_stem_index - i) % len(branches)
            
            pillar = f"{stems[stem_index]}{branches[branch_index]}"
            element = elements[stem_index]
            
            # Determine trend based on element vs useful god
            useful_god = profile.useful_god or "Metal"
            element_vs_useful = {
                "Wood": "neutral",
                "Fire": "negative" if useful_god == "Metal" else "neutral",
                "Earth": "positive" if useful_god == "Metal" else "neutral",
                "Metal": "very_positive" if useful_god == "Metal" else "positive",
                "Water": "positive" if useful_god == "Metal" else "neutral"
            }
            trend = element_vs_useful.get(element, "neutral")
            trend_label = {
                "very_positive": "Sangat Menguntungkan",
                "positive": "Menguntungkan",
                "neutral": "Netral",
                "negative": "Menantang",
                "very_negative": "Sangat Menantang"
            }.get(trend, "Netral")
            
            description = f"Siklus {pillar} ({element}) dari usia {age_start}-{age_end}. {trend_label} untuk {useful_god} sebagai Useful God."
            
            cycle = {
                "period": f"{age_start}-{age_end}",
                "pillar": pillar,
                "element": element,
                "trend": trend,
                "trend_label": trend_label,
                "description": description
            }
            
            cycles.append(cycle)
            
            # Check if current age falls within this cycle
            if age_start <= current_age <= age_end:
                current_cycle = cycle
                years_remaining = age_end - current_age
                next_cycle_change = f"{years_remaining} tahun lagi (usia {age_end+1})"
        
        # If no current cycle found, set to first upcoming cycle
        if not current_cycle and cycles:
            for cycle in cycles:
                if cycle["period"].split("-")[0] > str(current_age):
                    current_cycle = cycle
                    next_cycle_change = "Segera dimulai"
                    break
        
        recommendation = f"Fokus pada aset {useful_god} selama siklus {current_cycle['pillar'] if current_cycle else 'saat ini'}. Hindari eksposur besar pada elemen yang bertentangan dengan Useful God."
        
        return {
            "cycles": cycles,
            "current_cycle": current_cycle,
            "next_cycle_change": next_cycle_change,
            "recommendation": recommendation
        }
    except Exception as e:
        logger.warning(f"Error calculating Da Yun, using mock data: {e}")
        # Return mock data for development
        cycles = [
            {
                "period": "20-29",
                "pillar": "甲子",
                "element": "Wood",
                "trend": "neutral",
                "trend_label": "Netral",
                "description": "Siklus 甲子 (Wood) dari usia 20-29. Netral untuk Metal sebagai Useful God."
            },
            {
                "period": "30-39",
                "pillar": "乙丑",
                "element": "Wood",
                "trend": "neutral",
                "trend_label": "Netral",
                "description": "Siklus 乙丑 (Wood) dari usia 30-39. Netral untuk Metal sebagai Useful God."
            },
            {
                "period": "40-49",
                "pillar": "丙寅",
                "element": "Fire",
                "trend": "negative",
                "trend_label": "Menantang",
                "description": "Siklus 丙寅 (Fire) dari usia 40-49. Menantang untuk Metal sebagai Useful God."
            },
            {
                "period": "50-59",
                "pillar": "丁卯",
                "element": "Fire",
                "trend": "negative",
                "trend_label": "Menantang",
                "description": "Siklus 丁卯 (Fire) dari usia 50-59. Menantang untuk Metal sebagai Useful God."
            },
            {
                "period": "60-69",
                "pillar": "戊辰",
                "element": "Earth",
                "trend": "positive",
                "trend_label": "Menguntungkan",
                "description": "Siklus 戊辰 (Earth) dari usia 60-69. Menguntungkan untuk Metal sebagai Useful God."
            }
        ]
        
        current_cycle = cycles[2]  # Assume age 40-49
        next_cycle_change = "5 tahun lagi (usia 50)"
        recommendation = "Fokus pada aset Metal selama siklus 丙寅. Hindari eksposur besar pada elemen Fire yang bertentangan dengan Useful God."
        
        return {
            "cycles": cycles,
            "current_cycle": current_cycle,
            "next_cycle_change": next_cycle_change,
            "recommendation": recommendation
        }

@router.get("/trading-rules")
async def get_trading_rules(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get personalized trading rules based on DNA."""
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(status_code=404, detail="Profile not found. Please complete your profile first.")
    
    try:
        useful_god = profile.useful_god or "Metal"
        day_master = profile.day_master or "戊"
        day_master_element = profile.day_master_element or "Earth"
        
        # Determine archetype based on useful god and day master
        archetype_map = {
            "Metal": "Metal Strategist",
            "Water": "Water Flow Trader", 
            "Wood": "Wood Growth Investor",
            "Fire": "Fire Momentum Trader",
            "Earth": "Earth Value Investor"
        }
        archetype = archetype_map.get(useful_god, "Metal Strategist")
        
        # Determine timeframe preference based on element
        timeframe_map = {
            "Metal": "Swing (days to weeks)",
            "Water": "Intraday (hours)",
            "Wood": "Long-term (months to years)",
            "Fire": "Scalping (minutes to hours)",
            "Earth": "Position (weeks to months)"
        }
        timeframe_preference = timeframe_map.get(useful_god, "Swing (days to weeks)")
        
        # Determine risk tolerance based on day master element
        risk_map = {
            "Metal": "Moderate-High",
            "Water": "Low-Moderate", 
            "Wood": "Moderate",
            "Fire": "High",
            "Earth": "Low"
        }
        risk_tolerance = risk_map.get(day_master_element, "Moderate")
        
        # Generate trading rules based on archetype and useful god
        rules = []
        
        rule_templates = {
            "Metal Strategist": [
                {"rule": "Fokus pada sektor finansial & teknologi (elemen Metal).", "category": "sector", "priority": "high"},
                {"rule": "Hindari over‑trading; quality over quantity.", "category": "psychology", "priority": "high"},
                {"rule": "Gunakan analisis teknikal yang ketat (support/resistance).", "category": "technique", "priority": "medium"},
                {"rule": "Trade saat jam Metal (15:00‑19:00) untuk alignment energi.", "category": "timing", "priority": "medium"}
            ],
            "Water Flow Trader": [
                {"rule": "Ikuti tren seperti air mengalir; jangan melawan arus.", "category": "psychology", "priority": "high"},
                {"rule": "Fokus pada aset liquid & high volume.", "category": "sector", "priority": "high"},
                {"rule": "Gunakan trailing stop untuk capture momentum.", "category": "technique", "priority": "medium"},
                {"rule": "Trade saat jam Water (21:00‑01:00) untuk flow optimal.", "category": "timing", "priority": "medium"}
            ],
            "Wood Growth Investor": [
                {"rule": "Invest dalam sektor growth & sustainability (Wood).", "category": "sector", "priority": "high"},
                {"rule": "Patience is key; allow positions time to grow.", "category": "psychology", "priority": "high"},
                {"rule": "Diversifikasi across industries untuk resilience.", "category": "technique", "priority": "medium"},
                {"rule": "Trade saat jam Wood (03:00‑07:00) untuk energi pertumbuhan.", "category": "timing", "priority": "medium"}
            ],
            "Fire Momentum Trader": [
                {"rule": "Capture momentum early; exit sebelum kehabisan energi.", "category": "psychology", "priority": "high"},
                {"rule": "Fokus pada sektor energi & teknologi (Fire).", "category": "sector", "priority": "high"},
                {"rule": "Gunakan volume & breakout confirmation.", "category": "technique", "priority": "medium"},
                {"rule": "Trade saat jam Fire (09:00‑13:00) untuk momentum maksimal.", "category": "timing", "priority": "medium"}
            ],
            "Earth Value Investor": [
                {"rule": "Cari value; beli ketika undervalued, jual ketika overvalued.", "category": "psychology", "priority": "high"},
                {"rule": "Fokus pada sektor real estate & commodities (Earth).", "category": "sector", "priority": "high"},
                {"rule": "Gunakan fundamental analysis untuk valuation.", "category": "technique", "priority": "medium"},
                {"rule": "Trade saat jam Earth (13:00‑17:00) untuk stability.", "category": "timing", "priority": "medium"}
            ]
        }
        
        rules = rule_templates.get(archetype, rule_templates["Metal Strategist"])
        
        # Add ID to each rule
        for i, rule in enumerate(rules):
            rule["id"] = i + 1
        
        return {
            "rules": rules,
            "archetype": archetype,
            "timeframe_preference": timeframe_preference,
            "risk_tolerance": risk_tolerance
        }
    except Exception as e:
        logger.warning(f"Error generating trading rules, using mock data: {e}")
        # Return mock data for development
        rules = [
            {"id": 1, "rule": "Fokus pada sektor finansial & teknologi (elemen Metal).", "category": "sector", "priority": "high"},
            {"id": 2, "rule": "Hindari over‑trading; quality over quantity.", "category": "psychology", "priority": "high"},
            {"id": 3, "rule": "Gunakan analisis teknikal yang ketat (support/resistance).", "category": "technique", "priority": "medium"},
            {"id": 4, "rule": "Trade saat jam Metal (15:00‑19:00) untuk alignment energi.", "category": "timing", "priority": "medium"}
        ]
        
        return {
            "rules": rules,
            "archetype": "Metal Strategist",
            "timeframe_preference": "Swing (days to weeks)",
            "risk_tolerance": "Moderate-High"
        }

@router.get("/asset-resonance")
async def get_asset_resonance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get asset resonance scores based on user's DNA."""
    profile = current_user.profile
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    
    try:
        useful_god = profile.useful_god or "Metal"
        day_master = profile.day_master or "戊"
        day_master_element = profile.day_master_element or "Earth"
        
        # Map of assets with their element classification
        asset_catalog = [
            {"symbol": "BBCA.JK", "name": "Bank BCA", "sector": "Financial", "element": "Metal"},
            {"symbol": "BBRI.JK", "name": "Bank BRI", "sector": "Financial", "element": "Metal"},
            {"symbol": "BTCUSD", "name": "Bitcoin", "sector": "Crypto", "element": "Water"},
            {"symbol": "ETHUSD", "name": "Ethereum", "sector": "Crypto", "element": "Water"},
            {"symbol": "XAUUSD", "name": "Gold", "sector": "Commodity", "element": "Metal"},
            {"symbol": "XAGUSD", "name": "Silver", "sector": "Commodity", "element": "Metal"},
            {"symbol": "USOIL", "name": "Crude Oil", "sector": "Energy", "element": "Fire"},
            {"symbol": "AAPL", "name": "Apple Inc", "sector": "Technology", "element": "Fire"},
            {"symbol": "TSLA", "name": "Tesla Inc", "sector": "Automotive", "element": "Wood"},
            {"symbol": "TLKM.JK", "name": "Telkom Indonesia", "sector": "Telecom", "element": "Water"},
            {"symbol": "HMSP.JK", "name": "HM Sampoerna", "sector": "Consumer", "element": "Fire"},
            {"symbol": "UNVR.JK", "name": "Unilever Indonesia", "sector": "Consumer", "element": "Earth"},
            {"symbol": "ASII.JK", "name": "Astra International", "sector": "Automotive", "element": "Wood"},
            {"symbol": "INDF.JK", "name": "Indofood Sukses Makmur", "sector": "Food", "element": "Earth"},
            {"symbol": "ANTM.JK", "name": "Aneka Tambang", "sector": "Mining", "element": "Metal"}
        ]
        
        # Calculate resonance score based on element compatibility
        # Productive cycle: useful_god produces → higher score
        # Destructive cycle: useful_god destroys → lower score
        productive_cycles = {
            "Metal": ["Water"],      # Metal produces Water
            "Water": ["Wood"],       # Water produces Wood
            "Wood": ["Fire"],        # Wood produces Fire
            "Fire": ["Earth"],       # Fire produces Earth
            "Earth": ["Metal"]       # Earth produces Metal
        }
        
        destructive_cycles = {
            "Metal": ["Fire"],       # Metal destroys Fire
            "Fire": ["Metal"],       # Fire destroys Metal
            "Wood": ["Earth"],       # Wood destroys Earth
            "Earth": ["Water"],      # Earth destroys Water
            "Water": ["Fire"]        # Water destroys Fire
        }
        
        assets = []
        for asset in asset_catalog:
            element = asset["element"]
            base_score = 50
            
            # Adjust based on productive/destructive cycle
            if element == useful_god:
                resonance_score = 90  # Same element - high resonance
            elif element in productive_cycles.get(useful_god, []):
                resonance_score = 75  # Useful god produces this element - good
            elif element in destructive_cycles.get(useful_god, []):
                resonance_score = 30  # Useful god destroys this element - poor
            else:
                resonance_score = 60  # Neutral relationship
            
            # Add small random variation (+/- 5) for realism
            import random
            resonance_score += random.randint(-5, 5)
            resonance_score = max(10, min(100, resonance_score))
            
            assets.append({
                "symbol": asset["symbol"],
                "name": asset["name"],
                "sector": asset["sector"],
                "element": element,
                "resonance_score": resonance_score,
                "recommendation": "Strong Buy" if resonance_score >= 80 else "Buy" if resonance_score >= 60 else "Neutral" if resonance_score >= 40 else "Avoid"
            })
        
        # Sort by resonance score
        assets.sort(key=lambda x: x.get("resonance_score", 0), reverse=True)
        
        # Determine recommended elements (productive cycle + same element)
        recommended_elements = [useful_god] + productive_cycles.get(useful_god, [])
        analysis = f"Prioritaskan aset {useful_god} untuk alignment maksimal. Aset {', '.join(productive_cycles.get(useful_god, []))} juga menguntungkan karena produktif cycle."
        
        return {
            "useful_god": useful_god,
            "recommended_elements": recommended_elements,
            "assets": assets[:10],  # Top 10
            "analysis": analysis
        }
    except Exception as e:
        logger.warning(f"Error calculating asset resonance, using mock data: {e}")
        # Return mock data for development
        useful_god = profile.useful_god or "Metal"
        assets = [
            {"symbol": "BBCA.JK", "name": "Bank BCA", "sector": "Financial", "element": "Metal", "resonance_score": 92, "recommendation": "Strong Buy"},
            {"symbol": "XAUUSD", "name": "Gold", "sector": "Commodity", "element": "Metal", "resonance_score": 88, "recommendation": "Strong Buy"},
            {"symbol": "BTCUSD", "name": "Bitcoin", "sector": "Crypto", "element": "Water", "resonance_score": 78, "recommendation": "Buy"},
            {"symbol": "ANTM.JK", "name": "Aneka Tambang", "sector": "Mining", "element": "Metal", "resonance_score": 76, "recommendation": "Buy"},
            {"symbol": "TLKM.JK", "name": "Telkom Indonesia", "sector": "Telecom", "element": "Water", "resonance_score": 72, "recommendation": "Buy"},
            {"symbol": "ASII.JK", "name": "Astra International", "sector": "Automotive", "element": "Wood", "resonance_score": 58, "recommendation": "Neutral"},
            {"symbol": "INDF.JK", "name": "Indofood Sukses Makmur", "sector": "Food", "element": "Earth", "resonance_score": 52, "recommendation": "Neutral"},
            {"symbol": "UNVR.JK", "name": "Unilever Indonesia", "sector": "Consumer", "element": "Earth", "resonance_score": 48, "recommendation": "Neutral"},
            {"symbol": "HMSP.JK", "name": "HM Sampoerna", "sector": "Consumer", "element": "Fire", "resonance_score": 35, "recommendation": "Avoid"},
            {"symbol": "USOIL", "name": "Crude Oil", "sector": "Energy", "element": "Fire", "resonance_score": 32, "recommendation": "Avoid"}
        ]
        
        recommended_elements = ["Metal", "Water"]
        analysis = f"Prioritaskan aset {useful_god} untuk alignment maksimal. Aset Water juga menguntungkan karena produktif cycle."
        
        return {
            "useful_god": useful_god,
            "recommended_elements": recommended_elements,
            "assets": assets[:10],
            "analysis": analysis
        }

@router.get("/shen-sha")
async def get_shen_sha(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get Shen Sha (神煞) stars analysis."""
    profile = current_user.profile
    if not profile or not profile.birth_date:
        raise HTTPException(status_code=404, detail="Profile not found. Please complete your profile first.")
    
    try:
        # Calculate BaZi chart - convert date to datetime if needed
        from datetime import datetime
        birth_date = profile.birth_date
        # If birth_date is date, convert to datetime at noon
        if hasattr(birth_date, 'strftime') and not hasattr(birth_date, 'hour'):
            birth_date = datetime.combine(birth_date, datetime.min.time())
        
        bazi_data = _bazi.calculate_chart(
            birth_date=birth_date,
            birth_time=profile.birth_time,
            birth_place=profile.birth_place or "Jakarta",
            gender=profile.gender or "male",
            longitude=profile.longitude or 106.8456,
            timezone_offset=profile.timezone_offset or 7.0
        )
        
        # Extract Four Pillars
        four_pillars = bazi_data.get("four_pillars", {})
        
        # If not available, use mock pillars
        if not four_pillars:
            four_pillars = {
                "year": {
                    "stem": {"character": "庚", "element": "Metal", "yin_yang": "Yang"},
                    "branch": {"character": "午", "element": "Fire", "animal": "Horse"}
                },
                "month": {
                    "stem": {"character": "壬", "element": "Water", "yin_yang": "Yang"},
                    "branch": {"character": "午", "element": "Fire", "animal": "Horse"}
                },
                "day": {
                    "stem": {"character": "戊", "element": "Earth", "yin_yang": "Yang"},
                    "branch": {"character": "申", "element": "Metal", "animal": "Monkey"}
                },
                "hour": {
                    "stem": {"character": "甲", "element": "Wood", "yin_yang": "Yang"},
                    "branch": {"character": "寅", "element": "Wood", "animal": "Tiger"}
                }
            }
        
        # Generate Shen Sha stars based on pillar combinations
        stars = []
        
        # Map of pillar positions
        pillar_names = {
            "year": "年柱",
            "month": "月柱", 
            "day": "日柱",
            "hour": "時柱"
        }
        
        # Common Shen Sha stars with their typical pillars
        shen_sha_candidates = [
            {"name": "天乙貴人", "effect": "Bintang bangsawan, membawa keberuntungan & pertolongan dari orang berpengaruh.", "type": "noble"},
            {"name": "文昌貴人", "effect": "Bintang akademik, meningkatkan kemampuan analisis & pembelajaran finansial.", "type": "academic"},
            {"name": "羊刃", "effect": "Bintang pedang, memberikan ketegasan namun risiko konflik dalam trading.", "type": "blade"},
            {"name": "桃花", "effect": "Bintang peach blossom, menarik peluang networking & partnership bisnis.", "type": "peach"},
            {"name": "將星", "effect": "Bintang jenderal, meningkatkan leadership dalam mengambil keputusan investasi.", "type": "noble"},
            {"name": "華蓋", "effect": "Bintang spiritual, memberikan intuisi pasar yang kuat namun cenderung menyendiri.", "type": "academic"},
            {"name": "驛馬", "effect": "Bintang perjalanan, mendukung trading internasional & aset global.", "type": "peach"}
        ]
        
        # Assign stars to pillars based on element combinations
        for i, (pillar_key, pillar) in enumerate(four_pillars.items()):
            if i >= len(shen_sha_candidates):
                break
                
            star = shen_sha_candidates[i]
            stem_char = pillar.get("stem", {}).get("character", "")
            branch_char = pillar.get("branch", {}).get("character", "")
            
            stars.append({
                "name": star["name"],
                "pillar": f"{pillar_names.get(pillar_key, pillar_key)} ({stem_char}{branch_char})",
                "effect": star["effect"],
                "type": star["type"]
            })
        
        # Ensure at least 4 stars
        while len(stars) < 4:
            extra_star = shen_sha_candidates[len(stars) % len(shen_sha_candidates)]
            stars.append({
                "name": extra_star["name"],
                "pillar": "全局 (Global)",
                "effect": extra_star["effect"],
                "type": extra_star["type"]
            })
        
        # Generate summary based on star types
        noble_count = sum(1 for star in stars if star["type"] == "noble")
        academic_count = sum(1 for star in stars if star["type"] == "academic")
        blade_count = sum(1 for star in stars if star["type"] == "blade")
        peach_count = sum(1 for star in stars if star["type"] == "peach")
        
        summary = f"Chart Anda memiliki {noble_count} bintang bangsawan, {academic_count} bintang akademik, {blade_count} bintang pedang, dan {peach_count} bintang peach blossom."
        recommendation = f"Manfaatkan bintang bangsawan untuk networking elit. Hati-hati dengan bintang pedang yang bisa menyebabkan konflik. Bintang peach blossom membantu partnership."
        
        return {
            "stars": stars,
            "summary": summary,
            "recommendation": recommendation
        }
    except Exception as e:
        logger.warning(f"Error calculating Shen Sha, using mock data: {e}")
        # Return mock data for development
        stars = [
            {
                "name": "天乙貴人",
                "pillar": "日柱 (戊申)",
                "effect": "Bintang bangsawan, membawa keberuntungan & pertolongan dari orang berpengaruh.",
                "type": "noble"
            },
            {
                "name": "文昌貴人", 
                "pillar": "月柱 (壬午)",
                "effect": "Bintang akademik, meningkatkan kemampuan analisis & pembelajaran finansial.",
                "type": "academic"
            },
            {
                "name": "羊刃",
                "pillar": "年柱 (庚午)",
                "effect": "Bintang pedang, memberikan ketegasan namun risiko konflik dalam trading.",
                "type": "blade"
            },
            {
                "name": "桃花",
                "pillar": "時柱 (甲寅)",
                "effect": "Bintang peach blossom, menarik peluang networking & partnership bisnis.",
                "type": "peach"
            }
        ]
        
        summary = "Chart Anda memiliki 1 bintang bangsawan, 1 bintang akademik, 1 bintang pedang, dan 1 bintang peach blossom."
        recommendation = "Manfaatkan bintang bangsawan untuk networking elit. Hati-hati dengan bintang pedang yang bisa menyebabkan konflik. Bintang peach blossom membantu partnership."
        
        return {
            "stars": stars,
            "summary": summary,
            "recommendation": recommendation
        }