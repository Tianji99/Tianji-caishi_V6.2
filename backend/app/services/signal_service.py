# backend/app/services/signal_service.py
# Signal Service — Business Rules: score→signal, veto, asset alignment, position sizing
# Berdasarkan BUSINESS_RULES.md

from typing import Dict, Optional

# ── Signal Scale ──────────────────────────────────────────────────
SIGNAL_SCALE = {
    (85, 100): {"signal": "STRONG_BUY",  "label": "強烈買入", "color": "#16a34a", "emoji": "🟢🟢"},
    (70,  84): {"signal": "BUY",         "label": "買入",     "color": "#22c55e", "emoji": "🟢"},
    (45,  69): {"signal": "HOLD",        "label": "持有",     "color": "#eab308", "emoji": "🟡"},
    (25,  44): {"signal": "SELL",        "label": "賣出",     "color": "#f97316", "emoji": "🔴"},
    ( 0,  24): {"signal": "STRONG_SELL", "label": "強烈賣出", "color": "#dc2626", "emoji": "🔴🔴"},
}

# ── Element → Asset Mapping ───────────────────────────────────────
ELEMENT_ASSETS = {
    "Wood": {
        "sector":  "Technology & Growth",
        "assets":  ["NVDA","TLKM","GOTO","BUKA","META","TSLA"],
        "sectors": ["Tech","Software","EV","EdTech","Biotech"],
        "avoid":   ["Mining","Heavy industry"],
    },
    "Fire": {
        "sector":  "Energy & F&B",
        "assets":  ["ENRG","PGAS","XOM","CVX","ICBP","MYOR"],
        "sectors": ["Oil & Gas","F&B","Entertainment","Hospitality"],
        "avoid":   ["Finance","Insurance"],
    },
    "Earth": {
        "sector":  "Property & Infrastructure",
        "assets":  ["BSDE","CTRA","ANTM","ADHI","PTPP","WIKA"],
        "sectors": ["Real Estate","Construction","Mining","Agriculture"],
        "avoid":   ["Crypto","High-leverage FX"],
    },
    "Metal": {
        "sector":  "Gold, Crypto PoW & Finance",
        "assets":  ["XAU","XAG","BTC","LTC","BBRI","BMRI"],
        "sectors": ["Gold","Silver","Bitcoin","Banking","Insurance"],
        "avoid":   ["Tech momentum","Speculative growth"],
    },
    "Water": {
        "sector":  "FX, Bonds & Altcoin",
        "assets":  ["USD/IDR","EUR/USD","ETH","SOL","SBN","FR0100"],
        "sectors": ["Forex","Fixed Income","Liquid assets","DeFi"],
        "avoid":   ["Real estate","Long-term lock-up"],
    },
}

# ── Kelly Criterion (Energy-Adjusted) ────────────────────────────
POSITION_SIZE_TABLE = [
    (85, 100, 0.25, "Full position — 25% capital"),
    (70,  84, 0.15, "Standard position — 15% capital"),
    (55,  69, 0.08, "Half position — 8% capital"),
    (45,  54, 0.04, "Small position — 4% capital"),
    ( 0,  44, 0.00, "No new position"),
]

STOP_LOSS_TABLE = {
    "STRONG_BUY":  {"sl_pct": 3.0, "tp_pct": 9.0,  "rr": "1:3"},
    "BUY":         {"sl_pct": 5.0, "tp_pct": 10.0, "rr": "1:2"},
    "HOLD":        {"sl_pct": 7.0, "tp_pct": 7.0,  "rr": "1:1"},
    "SELL":        {"sl_pct": 0.0, "tp_pct": 0.0,  "rr": "N/A"},
    "STRONG_SELL": {"sl_pct": 0.0, "tp_pct": 0.0,  "rr": "N/A"},
}

MAX_LEVERAGE = {
    "STRONG_BUY":  2.0,
    "BUY":         1.5,
    "HOLD":        1.0,
    "SELL":        0.0,
    "STRONG_SELL": 0.0,
}

TIER_ACCESS = {
    "free":       ["consensus_score","signal","basic_chart"],
    "premium":    ["consensus_score","signal","basic_chart","all_engines","asset_alignment",
                   "position_sizing","best_windows","daily_briefing"],
    "enterprise": ["*"],  # all
}


class SignalService:
    """Business Rules: Signal, Position Sizing, Asset Alignment"""

    def score_to_signal(self, score: int, veto: Optional[Dict] = None) -> Dict:
        if veto and veto.get("is_vetoed"):
            return {
                "signal":    "HOLD",
                "label":     "持有 (Vetoed)",
                "color":     "#6b7280",
                "emoji":     "⛔",
                "score":     score,
                "vetoed":    True,
                "veto_reasons": veto.get("reasons", []),
            }

        for (lo, hi), info in SIGNAL_SCALE.items():
            if lo <= score <= hi:
                result = dict(info)
                result["score"]   = score
                result["vetoed"]  = False
                result["sl_info"] = STOP_LOSS_TABLE.get(info["signal"], {})
                result["leverage"]= MAX_LEVERAGE.get(info["signal"], 0.0)
                return result

        return {"signal": "HOLD", "label": "持有", "color": "#eab308",
                "emoji": "🟡", "score": score, "vetoed": False}

    def get_position_size(self, score: int, capital: float = 100.0) -> Dict:
        for (lo, hi, pct, label) in POSITION_SIZE_TABLE:
            if lo <= score <= hi:
                amount = capital * pct
                return {
                    "percentage": pct * 100,
                    "label":      label,
                    "amount":     round(amount, 2),
                    "capital":    capital,
                }
        return {"percentage": 0, "label": "No position", "amount": 0, "capital": capital}

    def get_asset_alignment(self, useful_god: str,
                             qimen_chart: Optional[Dict] = None,
                             almanac_chart: Optional[Dict] = None) -> Dict:
        base = ELEMENT_ASSETS.get(useful_god, ELEMENT_ASSETS["Metal"]).copy()

        # Boost from Qi Men gate element
        if qimen_chart:
            gate_info = qimen_chart.get("gate_info", {})
            gate_elem = gate_info.get("element", "")
            if gate_elem and gate_elem in ELEMENT_ASSETS:
                gate_assets = ELEMENT_ASSETS[gate_elem]
                extra = [a for a in gate_assets["assets"] if a not in base["assets"]]
                base["boosted_assets"] = extra[:3]
                base["gate_boost"]     = f"Qi Men {qimen_chart.get('gate','')} ({gate_elem})"

        # Almanac officer filter
        if almanac_chart:
            officer = almanac_chart.get("day_officer", "")
            if officer in ["破", "閉", "危"]:
                base["warning"] = f"Almanac {officer} day — trade cautiously"
                base["assets"]  = base["assets"][:2]  # limit options on bad days

        return {
            "useful_god":      useful_god,
            "primary_sector":  base.get("sector", ""),
            "recommended":     base.get("assets", []),
            "avoid":           base.get("avoid", []),
            "boosted":         base.get("boosted_assets", []),
            "gate_boost":      base.get("gate_boost", ""),
            "warning":         base.get("warning", ""),
        }

    def check_tier_access(self, tier: str, feature: str) -> bool:
        allowed = TIER_ACCESS.get(tier, TIER_ACCESS["free"])
        return "*" in allowed or feature in allowed

    def build_executive_summary(self, energy_data: Dict, tier: str = "premium") -> Dict:
        score    = energy_data.get("consensus_score", 50)
        signal   = energy_data.get("signal", {})
        trend    = energy_data.get("trend", "Stable →")
        veto     = energy_data.get("veto", {})
        asset    = energy_data.get("asset_alignment", {})
        almanac  = energy_data.get("almanac", {})

        engines  = energy_data.get("engines", {})
        bazi_s   = engines.get("bazi", {}).get("score", 50)
        qimen_s  = engines.get("qimen", {}).get("score", 50)
        ziwei_s  = engines.get("ziwei", {}).get("score", 50)

        position = self.get_position_size(score)

        headline = self._build_headline(score, signal, veto)
        action   = self._build_action(signal, asset, position)

        return {
            "headline":       headline,
            "action":         action,
            "score":          score,
            "signal":         signal,
            "trend":          trend,
            "position":       position,
            "asset_alignment":asset,
            "daily_stars":    {
                "bazi_score":  bazi_s,
                "qimen_score": qimen_s,
                "ziwei_score": ziwei_s,
            },
            "almanac_note":   almanac.get("chart", {}).get("day_officer", ""),
            "sl_tp":          STOP_LOSS_TABLE.get(signal.get("signal","HOLD"),{}),
            "is_vetoed":      veto.get("is_vetoed", False),
            "veto_reasons":   veto.get("reasons", []),
        }

    def _build_headline(self, score: int, signal: Dict, veto: Dict) -> str:
        sig = signal.get("signal", "HOLD")
        emoji = signal.get("emoji", "🟡")
        if veto.get("is_vetoed"):
            reasons = " | ".join(veto.get("reasons", []))
            return f"⛔ HOLD — Veto aktif: {reasons}"
        if sig == "STRONG_BUY":  return f"{emoji} Momentum sangat kuat — waktu terbaik masuk pasar"
        if sig == "BUY":         return f"{emoji} Momentum positif — pertimbangkan posisi baru"
        if sig == "HOLD":        return f"{emoji} Energi netral — tahan posisi, tunggu konfirmasi"
        if sig == "SELL":        return f"{emoji} Energi melemah — kurangi eksposur"
        return f"{emoji} Energi sangat lemah — keluar dari posisi, hindari pasar"

    def _build_action(self, signal: Dict, asset: Dict, position: Dict) -> str:
        sig    = signal.get("signal", "HOLD")
        sector = asset.get("primary_sector", "")
        pct    = position.get("percentage", 0)
        assets = ", ".join(asset.get("recommended", [])[:3])
        if sig in ["STRONG_BUY", "BUY"]:
            return f"Fokus: {sector} | Aset: {assets} | Posisi: {pct}% kapital"
        if sig == "HOLD":
            return "Pertahankan posisi saat ini, tidak ada aksi baru"
        return "Kurangi/tutup posisi — hindari entry baru"
