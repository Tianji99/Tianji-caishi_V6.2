# backend/app/services/energy_service.py
# FIX v6.3.2 — Emergency fix 500 Internal Server Error
#
# ROOT CAUSE 500:
#   energy_service.py v6.3.1 import BRANCH_ANIMALS dari bazi_engine_v2
#   → Jika server punya versi bazi_engine_v2 yang tidak export BRANCH_ANIMALS
#   → ImportError saat module load → seluruh /energy/calculate = 500
#
# FIX v6.3.2:
#   1. Defensive import: try v2, fallback ke v1 jika gagal
#   2. BRANCH_ANIMALS inline — tidak bergantung import dari engine
#   3. Setiap engine init dibungkus try/except
#   4. Detailed traceback logging untuk debug di server

from datetime import datetime, time, date
from typing import Dict, Optional, Any
import logging
import traceback

logger = logging.getLogger(__name__)

# ── Defensive import ──────────────────────────────────────────────
_bazi_engine_version = "unknown"
_BA_import = None
STEM_ELEMENTS = {}
BRANCH_ELEMENTS = {}

try:
    from ..engines.bazi_engine_v2 import BaZiEngineV2 as _BaZiClass
    from ..engines.bazi_engine_v2 import STEM_ELEMENTS, BRANCH_ELEMENTS
    try:
        from ..engines.bazi_engine_v2 import BRANCH_ANIMALS as _BA_import
    except ImportError:
        pass
    _bazi_engine_version = "v2"
    logger.info("BaZi Engine v2 loaded")
except ImportError as _e:
    logger.warning(f"BaZiEngineV2 unavailable ({_e}), falling back to v1")
    try:
        from ..engines.bazi_engine import BaZiEngine as _BaZiClass
        from ..engines.bazi_engine import STEM_ELEMENTS, BRANCH_ELEMENTS
        _bazi_engine_version = "v1"
        logger.info("BaZi Engine v1 loaded (fallback)")
    except ImportError as _e2:
        logger.error(f"CRITICAL: Both BaZi engines failed: {_e2}")
        _BaZiClass = None
        _bazi_engine_version = "none"

from ..engines.qimen_engine    import QiMenEngine
from ..engines.ziwei_engine    import ZiWeiEngine
from ..engines.fengshui_engine import FengShuiEngine
from ..engines.liuyao_engine   import LiuYaoEngine
from ..engines.almanac_engine  import AlmanacEngine

# BRANCH_ANIMALS inline — selalu tersedia
BRANCH_ANIMALS = _BA_import or {
    "子":"Rat","丑":"Ox","寅":"Tiger","卯":"Rabbit","辰":"Dragon","巳":"Snake",
    "午":"Horse","未":"Goat","申":"Monkey","酉":"Rooster","戌":"Dog","亥":"Pig",
}

ENGINE_WEIGHTS = {"bazi":0.35,"ziwei":0.25,"qimen":0.20,"fengshui":0.10,"liuyao":0.10}

FIBO_ZONES = [
    (78.6,100,"Peak Zone","Energi sangat tinggi. Waspada reversal."),
    (61.8,78.6,"Golden Zone 🌟","Zona emas. Entry terbaik."),
    (50.0,61.8,"Momentum Building","Energi positif, scale in on dip."),
    (38.2,50.0,"Neutral Zone","Energi netral. Wait and see."),
    (23.6,38.2,"Recovery Zone","Energi pulih. Accumulate selektif."),
    (0.0,23.6,"Deep Value Zone","Energi lemah. Akumulasi jangka panjang."),
]

PILLAR_TRADING_MEANING = {
    "year":  {"label":"年柱 Pilar Tahun","meaning":"Energi makro & latar belakang keturunan.","trading_role":"Macro background"},
    "month": {"label":"月柱 Pilar Bulan","meaning":"Energi profesional & sektor industri.","trading_role":"Sector alignment"},
    "day":   {"label":"日柱 Pilar Hari (Day Master)","meaning":"Kepribadian trading inti — gaya eksekusi dan toleransi risiko.","trading_role":"Trading DNA"},
    "hour":  {"label":"時柱 Pilar Jam","meaning":"Aset & kekayaan. Instrumen yang paling resonan.","trading_role":"Asset & timing"},
}
ELEMENT_TRADING_STYLE = {
    "Wood":"Growth investor — visi jangka panjang, sabar akumulasi.",
    "Fire":"Momentum trader — breakout hunter, disiplin stop loss ketat.",
    "Earth":"Value investor — contrarian, beli saat fear, anti-FOMO.",
    "Metal":"Scalper/precision — eksekusi cepat, tegas, cut loss tanpa ragu.",
    "Water":"Swing trader — fleksibel, adaptif, baca tren besar.",
}
DM_ARCHETYPE = {
    "甲":"Wood Yang — 🌳 Visioner Kuat.",
    "乙":"Wood Yin  — 🌿 Fleksibel.",
    "丙":"Fire Yang — ☀️ Momentum Leader.",
    "丁":"Fire Yin  — 🕯 Detail Trader.",
    "戊":"Earth Yang — 🏔 Value Fortress.",
    "己":"Earth Yin  — 🌾 Harvest Patient.",
    "庚":"Metal Yang — ⚔️ Decisive Scalper.",
    "辛":"Metal Yin  — 💎 Precision Value.",
    "壬":"Water Yang — 🌊 Macro Swing.",
    "癸":"Water Yin  — 💧 Quiet Flow.",
}
USEFUL_GOD_ASSETS = {
    "Wood":["NVDA","TLKM","GOTO","TSLA","META"],
    "Fire":["PGAS","ANTM","ENRG","ETH","ICBP"],
    "Earth":["BSDE","CTRA","ASII","ANTM","PTBA"],
    "Metal":["XAU","XAG","BTC","BBRI","BMRI"],
    "Water":["BBCA","ETH","SOL","USDIDR","SBN"],
}


class EnergyService:
    def __init__(self):
        self.bazi      = self._safe_init(_BaZiClass,    "BaZi")
        self.qimen     = self._safe_init(QiMenEngine,   "QiMen")
        self.ziwei     = self._safe_init(ZiWeiEngine,   "ZiWei")
        self.fengshui  = self._safe_init(FengShuiEngine,"FengShui")
        self.liuyao    = self._safe_init(LiuYaoEngine,  "LiuYao")
        self.almanac   = self._safe_init(AlmanacEngine, "Almanac")
        logger.info(f"EnergyService ready | BaZi:{_bazi_engine_version}")

    def _safe_init(self, cls, name):
        if cls is None:
            return None
        try:
            obj = cls()
            return obj
        except Exception as e:
            logger.error(f"{name} init failed: {e}")
            return None

    def calculate_full_energy(self, profile: Any, current_dt: Optional[datetime] = None, lat: Optional[float] = None, lon: Optional[float] = None, qimen_ju: int = 1, **kwargs) -> Dict:
        if current_dt is None:
            current_dt = datetime.now()

        try:
            # Handle both dict and object
            if isinstance(profile, dict):
                birth_date = profile.get('birth_date')
                birth_time_str = profile.get('birth_time')
                gender = profile.get('gender', 'male')
                longitude = profile.get('longitude', 107.0)
                tz_offset = profile.get('timezone_offset', 7.0)
                birth_place = profile.get('birth_place', 'Jakarta')
            else:
                birth_date = getattr(profile, 'birth_date', None)
                birth_time_str = getattr(profile, 'birth_time', None)
                gender = getattr(profile, 'gender', 'male') or 'male'
                longitude = getattr(profile, 'longitude', 107.0) or 107.0
                tz_offset = getattr(profile, 'timezone_offset', 7.0) or 7.0
                birth_place = getattr(profile, 'birth_place', 'Jakarta') or 'Jakarta'
            
            # Parse datetime using raw values
            birth_dt = self._parse_birth_datetime_raw(birth_date, birth_time_str)
            birth_time = birth_dt.time()
        except Exception as e:
            logger.warning(f"Profile parse: {e}")
            birth_dt=datetime(1990,1,1,12,0); birth_time=time(12,0)
            gender='male'; longitude=107.0; tz_offset=7.0; birth_place='Jakarta'

        bazi_chart, bazi_score = {}, 50
        if self.bazi:
            try:
                bazi_chart = self.bazi.calculate_chart(birth_dt,birth_time,birth_place,gender,longitude,tz_offset)
                bazi_score = self.bazi.calculate_energy_score(bazi_chart, current_dt)
                try:
                    bazi_chart["pillar_explanations"] = self._build_pillar_explanations(bazi_chart)
                    bazi_chart["trading_archetype"]   = DM_ARCHETYPE.get(bazi_chart.get("day_master",""),"")
                except Exception as ex:
                    logger.warning(f"pillar_explanations: {ex}")
            except Exception as e:
                logger.error(f"BaZi error: {e}\n{traceback.format_exc()}")

        ziwei_chart, ziwei_score = {}, 50
        if self.ziwei:
            try:
                ziwei_chart = self.ziwei.calculate_chart(birth_dt,birth_time,gender,current_dt)
                ziwei_score = self.ziwei.calculate_energy_score(ziwei_chart)
            except Exception as e: logger.error(f"ZiWei: {e}")

        qimen_chart, qimen_score = {}, 50
        if self.qimen:
            try:
                qimen_chart = self.qimen.calculate_chart(current_dt, current_dt.time())
                qimen_score = self.qimen.calculate_energy_score(qimen_chart, profile)
            except Exception as e: logger.error(f"QiMen: {e}")

        fengshui_chart, fengshui_score = {}, 50
        if self.fengshui:
            try:
                kua = bazi_chart.get("kua_number") or self.fengshui_kua_fallback(birth_dt, gender)
                fengshui_chart = self.fengshui.calculate_chart(kua, current_dt)
                fengshui_score = self.fengshui.calculate_energy_score(fengshui_chart, profile)
            except Exception as e: logger.error(f"FengShui: {e}")

        liuyao_chart, liuyao_score = {}, 50
        if self.liuyao:
            try:
                liuyao_chart = self.liuyao.cast_hexagram(current_dt, current_dt.time())
                liuyao_score = self.liuyao.calculate_energy_score(liuyao_chart)
            except Exception as e: logger.error(f"LiuYao: {e}")

        almanac_chart, almanac_modifier = {}, 0
        if self.almanac:
            try:
                almanac_chart    = self.almanac.calculate_chart(current_dt)
                day_branch_birth = bazi_chart.get("pillars",{}).get("day",{}).get("branch")
                almanac_modifier = self.almanac.calculate_modifier(almanac_chart, day_branch_birth)
            except Exception as e: logger.error(f"Almanac: {e}")

        raw = (bazi_score*ENGINE_WEIGHTS["bazi"] + ziwei_score*ENGINE_WEIGHTS["ziwei"] +
               qimen_score*ENGINE_WEIGHTS["qimen"] + fengshui_score*ENGINE_WEIGHTS["fengshui"] +
               liuyao_score*ENGINE_WEIGHTS["liuyao"])
        consensus_score = max(0, min(100, round(raw + almanac_modifier)))

        veto = self._check_veto(almanac_chart, bazi_chart, qimen_chart)
        if veto["is_vetoed"]: consensus_score = min(consensus_score, 15)

        trend = self._calculate_trend(profile, current_dt)

        try:
            from .signal_service import SignalService
            sig_svc    = SignalService()
            useful_god = bazi_chart.get("useful_god","Metal") if bazi_chart else "Metal"
            asset_align = sig_svc.get_asset_alignment(useful_god, qimen_chart, almanac_chart)
            signal      = sig_svc.score_to_signal(consensus_score, veto)
        except Exception as e:
            logger.error(f"SignalService: {e}")
            useful_god  = bazi_chart.get("useful_god","Metal") if bazi_chart else "Metal"
            asset_align = {}
            signal      = {"signal":"HOLD","label":"持有","score":consensus_score,"vetoed":False}

        return {
            "consensus_score": consensus_score,
            "personal_score":  consensus_score,
            "market_score":    50,
            "alignment_multiplier": 1.0,
            "signal":          signal,
            "trend":           trend,
            "veto":            veto,
            "asset_alignment": asset_align,
            "fibonacci_zone":  self._get_fibo_zone(consensus_score),
            "engines": {
                "bazi":     {"score":bazi_score,    "weight":"35%","chart":bazi_chart},
                "ziwei":    {"score":ziwei_score,   "weight":"25%","chart":ziwei_chart},
                "qimen":    {"score":qimen_score,   "weight":"20%","chart":qimen_chart},
                "fengshui": {"score":fengshui_score,"weight":"10%","chart":fengshui_chart},
                "liuyao":   {"score":liuyao_score,  "weight":"10%","chart":liuyao_chart},
            },
            "almanac": {"chart":almanac_chart,"modifier":almanac_modifier},
            "metadata": {
                "calculated_at":      current_dt.isoformat(),
                "birth_date":         birth_dt.date().isoformat(),
                "useful_god":         useful_god,
                "day_master":         bazi_chart.get("day_master"),
                "day_master_element": bazi_chart.get("day_master_element"),
                "engine_version":     _bazi_engine_version,
            }
        }

    def _build_pillar_explanations(self, chart: Dict) -> Dict:
        PRODUCES = {"Wood":"Fire","Fire":"Earth","Earth":"Metal","Metal":"Water","Water":"Wood"}
        CONTROLS = {"Wood":"Earth","Earth":"Water","Water":"Fire","Fire":"Metal","Metal":"Wood"}
        explanations = {}
        pillars    = chart.get("pillars", {})
        day_master = chart.get("day_master","")
        useful_god = chart.get("useful_god","Metal")
        dm_elem    = chart.get("day_master_element","Metal")

        for pname, pdata in pillars.items():
            if not pdata: continue
            stem=pdata.get("stem",""); branch=pdata.get("branch","")
            elem=pdata.get("element",""); pol=pdata.get("polarity","")
            animal=BRANCH_ANIMALS.get(branch,"")
            hidden=pdata.get("hidden_stems",[])
            hidden_desc=""
            if hidden:
                parts=[]
                for h in hidden:
                    if isinstance(h,(list,tuple)) and len(h)>=1:
                        s=h[0]; parts.append(f"{s}({STEM_ELEMENTS.get(s,'?')})")
                    elif isinstance(h,dict):
                        parts.append(f"{h.get('stem','')}({h.get('element','?')})")
                if parts: hidden_desc=f"Tersembunyi: {', '.join(parts)}"
            meta=PILLAR_TRADING_MEANING.get(pname,{})
            if elem==useful_god: en=f"✅ {elem} = Useful God"
            elif PRODUCES.get(elem)==useful_god: en=f"🔷 {elem} menghasilkan {useful_god}"
            elif CONTROLS.get(elem)==useful_god: en=f"⚠️ {elem} mengontrol {useful_god}"
            else: en=f"➖ {elem} netral"
            explanations[pname]={"label":meta.get("label",pname),"pillar_text":f"{stem}{branch}",
                "stem":stem,"branch":branch,"element":elem,"polarity":pol,"animal":animal,
                "hidden_stems_desc":hidden_desc,"trading_role":meta.get("trading_role",""),
                "meaning":meta.get("meaning",""),"energy_note":en}

        lp=chart.get("luck_pillars",{})
        lp_elem=lp.get("active_element","")
        if lp.get("active_stem"):
            if lp_elem==useful_god: ln=f"🌟 Da Yun selaras Useful God"
            elif PRODUCES.get(lp_elem)==useful_god: ln=f"✅ Da Yun mendukung"
            else: ln=f"⚠️ Da Yun ({lp_elem}) kurang mendukung"
        else: ln=""
        explanations["day_master_summary"]={
            "stem":day_master,"element":dm_elem,"strength":chart.get("day_master_strength",""),
            "archetype":DM_ARCHETYPE.get(day_master,""),"style":ELEMENT_TRADING_STYLE.get(dm_elem,""),
            "useful_god":useful_god,"recommended_assets":USEFUL_GOD_ASSETS.get(useful_god,[]),
            "useful_god_note":f"Useful God Anda adalah {useful_god}. Fokus pada aset berelemen {useful_god}.",
            "luck_pillar_note":ln}
        return explanations

    def _get_fibo_zone(self, score:int) -> Dict:
        for lo,hi,name,desc in FIBO_ZONES:
            if lo<=score<=hi: return {"zone":name,"description":desc,"score":score,"lower":lo,"upper":hi}
        return {"zone":"Neutral Zone","description":"Energi netral.","score":score,"lower":38.2,"upper":50.0}

    def _check_veto(self, almanac:Dict, bazi:Dict, qimen:Dict) -> Dict:
        reasons=[]
        if almanac.get("is_break_day"): reasons.append("破日 (Break Day)")
        if almanac.get("is_danger_day"): reasons.append("危日 (Danger Day)")
        if bazi and "空亡" in bazi.get("shen_sha",[]): reasons.append("空亡 (Void) in Ba Zi")
        if qimen and qimen.get("gate")=="死門": reasons.append("死門 (Death Gate) in Qi Men — do not trade")
        return {"is_vetoed":len(reasons)>0,"reasons":reasons}

    def _calculate_trend(self, profile:Any, current_dt:datetime) -> str:
        if not self.bazi: return "Stable →"
        try:
            birth_dt=self._parse_birth_datetime(profile)
            gender=getattr(profile,'gender','male') or 'male'
            longitude=getattr(profile,'longitude',107.0) or 107.0
            tz_offset=getattr(profile,'timezone_offset',7.0) or 7.0
            chart=self.bazi.calculate_chart(birth_dt,time(12,0),"",gender,longitude,tz_offset)
            from datetime import timedelta
            scores=[self.bazi.calculate_energy_score(chart,current_dt+timedelta(days=d)) for d in range(1,4)]
            today=self.bazi.calculate_energy_score(chart,current_dt)
            avg_f=sum(scores)/len(scores) if scores else today
            if avg_f>today+8: return "Rising ↑"
            if avg_f<today-8: return "Declining ↓"
            return "Stable →"
        except Exception: return "Stable →"

    def calculate_forecast(self, profile:Any, days:int=7) -> list:
        from datetime import timedelta
        results=[]; now=datetime.now()
        if not self.bazi: return results
        try:
            birth_dt=self._parse_birth_datetime(profile)
            gender=getattr(profile,'gender','male') or 'male'
            longitude=getattr(profile,'longitude',107.0) or 107.0
            tz_offset=getattr(profile,'timezone_offset',7.0) or 7.0
            chart=self.bazi.calculate_chart(birth_dt,time(12,0),"",gender,longitude,tz_offset)
            for d in range(days):
                target=now+timedelta(days=d)
                try:
                    alm=self.almanac.calculate_chart(target) if self.almanac else {}
                    qm=self.qimen.calculate_chart(target,target.time()) if self.qimen else {}
                    bs=self.bazi.calculate_energy_score(chart,target)
                    am=self.almanac.calculate_modifier(alm,chart.get("pillars",{}).get("day",{}).get("branch")) if self.almanac else 0
                    qs=self.qimen.calculate_energy_score(qm) if self.qimen else 50
                    ds=max(0,min(100,int(bs*0.55+qs*0.30+50*0.15+am)))
                    vt=self._check_veto(alm,chart,qm)
                    if vt["is_vetoed"]: ds=min(ds,15)
                    fz=self._get_fibo_zone(ds); gate=qm.get("gate","景門"); off=alm.get("day_officer","平")
                except Exception as ex:
                    logger.warning(f"Forecast d+{d}: {ex}")
                    ds=50; fz=self._get_fibo_zone(50); gate="景門"; off="平"; vt={"is_vetoed":False,"reasons":[]}
                day_names={0:"Sen",1:"Sel",2:"Rab",3:"Kam",4:"Jum",5:"Sab",6:"Min"}
                results.append({"date":target.strftime("%Y-%m-%d"),"day_name":day_names.get(target.weekday(),""),
                    "score":ds,"fibo_zone":fz["zone"],"gate":gate,"officer":off,
                    "is_vetoed":vt["is_vetoed"],"veto_reasons":vt.get("reasons",[]),"day_offset":d})
        except Exception as e:
            logger.error(f"calculate_forecast: {e}\n{traceback.format_exc()}")
        return results

    def _parse_birth_datetime(self, profile:Any) -> datetime:
        birth_date=getattr(profile,'birth_date',None); birth_time=getattr(profile,'birth_time',None)
        if birth_date is None: return datetime(1990,1,1,12,0)
        
        # Parse birth_date (could be string, date, or datetime)
        dt = None
        if isinstance(birth_date, datetime):
            dt = birth_date
        elif isinstance(birth_date, date):
            dt = datetime(birth_date.year, birth_date.month, birth_date.day)
        elif isinstance(birth_date, str):
            try:
                # Try ISO format "YYYY-MM-DD"
                from datetime import date as date_class
                parsed_date = date_class.fromisoformat(birth_date)
                dt = datetime(parsed_date.year, parsed_date.month, parsed_date.day)
            except Exception:
                logger.warning(f"Failed to parse birth_date string: {birth_date}")
                return datetime(1990,1,1,12,0)
        elif hasattr(birth_date,'year'):
            # SQLAlchemy model or similar
            dt = datetime(birth_date.year, birth_date.month, birth_date.day)
        else:
            return datetime(1990,1,1,12,0)
        
        # Parse birth_time
        if birth_time:
            if isinstance(birth_time, time):
                dt = dt.replace(hour=birth_time.hour, minute=birth_time.minute, second=birth_time.second)
            elif isinstance(birth_time, str):
                parts = birth_time.split(':')
                if len(parts) >= 2:
                    try:
                        hour = int(parts[0])
                        minute = int(parts[1])
                        second = int(parts[2]) if len(parts) >= 3 else 0
                        dt = dt.replace(hour=hour, minute=minute, second=second)
                    except Exception:
                        logger.warning(f"Failed to parse birth_time: {birth_time}")
                        pass
        return dt

    def _parse_birth_datetime_raw(self, birth_date, birth_time_str):
        """Parse birth datetime from raw values (could be None, string, date, datetime)."""
        from datetime import datetime, date, time
        if birth_date is None:
            return datetime(1990,1,1,12,0)
        
        dt = None
        if isinstance(birth_date, datetime):
            dt = birth_date
        elif isinstance(birth_date, date):
            dt = datetime(birth_date.year, birth_date.month, birth_date.day)
        elif isinstance(birth_date, str):
            try:
                # Try ISO format "YYYY-MM-DD"
                parsed_date = date.fromisoformat(birth_date)
                dt = datetime(parsed_date.year, parsed_date.month, parsed_date.day)
            except Exception:
                logger.warning(f"Failed to parse birth_date string: {birth_date}")
                return datetime(1990,1,1,12,0)
        elif hasattr(birth_date, 'year'):
            dt = datetime(birth_date.year, birth_date.month, birth_date.day)
        else:
            return datetime(1990,1,1,12,0)
        
        # Parse birth_time
        if birth_time_str:
            if isinstance(birth_time_str, time):
                dt = dt.replace(hour=birth_time_str.hour, minute=birth_time_str.minute, second=birth_time_str.second)
            elif isinstance(birth_time_str, str):
                parts = birth_time_str.split(':')
                if len(parts) >= 2:
                    try:
                        hour = int(parts[0])
                        minute = int(parts[1])
                        second = int(parts[2]) if len(parts) >= 3 else 0
                        dt = dt.replace(hour=hour, minute=minute, second=second)
                    except Exception:
                        logger.warning(f"Failed to parse birth_time: {birth_time_str}")
                        pass
        return dt

    def fengshui_kua_fallback(self, birth_dt:datetime, gender:str) -> int:
        year=birth_dt.year; digits=sum(int(d) for d in str(year))
        while digits>9: digits=sum(int(d) for d in str(digits))
        if gender.lower() in ['male','m','pria']: kua=(10-digits)%9 if year<2000 else (9-digits)%9
        else: kua=(digits+5)%9 if year<2000 else (digits+6)%9
        return 9 if kua==0 else kua
