from app.repositories.order_repo import OrderRepository

class AnalyticsService:
    @staticmethod
    async def get_profit_loss_report():
        """
        Logic: Fetches the aggregated financial data from the repository.
        You could add logic here to filter by 'date range' in the future.
        """
        stats = await OrderRepository.get_analytics()
        
        # Add a calculated field for Margin Percentage
        if stats.get("total_revenue", 0) > 0:
            stats["profit_margin_pct"] = (stats["net_profit"] / stats["total_revenue"]) * 100
        else:
            stats["profit_margin_pct"] = 0
            
        return stats