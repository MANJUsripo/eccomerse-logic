from fastapi import APIRouter, Depends
from app.services.analytics_service import AnalyticsService
from app.api.deps import require_role

router = APIRouter()

@router.get("/profit-loss", dependencies=[Depends(require_role(["manager"]))])
async def get_financial_report():
    """
    Returns high-level financial metrics (Total Revenue, Orders by Customer).
    """
    return await AnalyticsService.get_profit_loss_report()