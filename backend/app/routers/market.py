# backend/app/routers/market.py
from fastapi import APIRouter, Depends
from ..dependencies import get_current_user
from ..models.user import User

router = APIRouter(prefix="/market", tags=["market"])

SAMPLE_MARKET = [
    {"symbol":"BBRI","name":"Bank BRI","price":4320,"change_pct":1.2,"element":"Metal","sector":"Banking"},
    {"symbol":"TLKM","name":"Telkom Indonesia","price":3890,"change_pct":-0.5,"element":"Wood","sector":"Telecom"},
    {"symbol":"GOTO","name":"GoTo Group","price":62,"change_pct":2.1,"element":"Wood","sector":"Tech"},
    {"symbol":"ANTM","name":"Aneka Tambang","price":1640,"change_pct":0.8,"element":"Earth","sector":"Mining"},
    {"symbol":"PGAS","name":"PGN","price":1590,"change_pct":-1.1,"element":"Fire","sector":"Energy"},
    {"symbol":"BSDE","name":"BSD City","price":1320,"change_pct":0.3,"element":"Earth","sector":"Property"},
    {"symbol":"XAU","name":"Gold","price":2340,"change_pct":0.6,"element":"Metal","sector":"Commodity"},
    {"symbol":"BTC","name":"Bitcoin","price":82000,"change_pct":1.8,"element":"Metal","sector":"Crypto"},
    {"symbol":"ETH","name":"Ethereum","price":3800,"change_pct":2.3,"element":"Water","sector":"Crypto"},
]


@router.get("/overview")
def get_market_overview(_: User = Depends(get_current_user)):
    return {"assets": SAMPLE_MARKET, "market_session": "IDX Regular", "updated_at": "live"}


@router.get("/assets")
def get_assets(element: str = None, _: User = Depends(get_current_user)):
    data = SAMPLE_MARKET
    if element:
        data = [a for a in data if a["element"].lower() == element.lower()]
    return data
