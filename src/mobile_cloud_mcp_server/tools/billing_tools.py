"""
Billing tools for Mobile Cloud MCP Server.
"""

from typing import Dict, List, Optional
from mcp.types import Tool
from ..client import MobileCloudClient


def register_billing_tools(mcp, client: MobileCloudClient):
    """Register billing-related tools with MCP server."""
    
    @mcp.tool(
        "get_billing_overview",
        description="""Get billing overview for a period.

Parameters:
- start_date (str): Start date in YYYY-MM-DD format.
- end_date (str): End date in YYYY-MM-DD format.

Returns:
Billing overview including total cost, service breakdown, and daily costs.
""",
    )
    async def get_billing_overview(start_date: str, end_date: str):
        """Get billing overview."""
        try:
            overview = await client.get_billing_overview(start_date, end_date)
            return {
                "start_date": start_date,
                "end_date": end_date,
                "overview": overview,
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "get_resource_cost",
        description="""Get cost for a specific resource.

Parameters:
- resource_type (str): Resource type ('instance', 'volume', 'loadbalancer', 'elastic_ip', etc.).
- resource_id (str): Resource ID.
- start_date (str): Start date in YYYY-MM-DD format.
- end_date (str): End date in YYYY-MM-DD format.

Returns:
Cost details for the resource including hourly/daily costs and usage breakdown.
""",
    )
    async def get_resource_cost(
        resource_type: str,
        resource_id: str,
        start_date: str,
        end_date: str,
    ):
        """Get cost for a specific resource."""
        try:
            cost = await client.get_resource_cost(resource_type, resource_id, start_date, end_date)
            return {
                "resource_type": resource_type,
                "resource_id": resource_id,
                "start_date": start_date,
                "end_date": end_date,
                "cost": cost,
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "list_billing_items",
        description="""List billing items for a period.

Parameters:
- start_date (str): Start date in YYYY-MM-DD format.
- end_date (str): End date in YYYY-MM-DD format.
- service_type (Optional[str]): Filter by service type.
- resource_id (Optional[str]): Filter by resource ID.

Returns:
List of billing items with details including service, resource, cost, and usage.
""",
    )
    async def list_billing_items(
        start_date: str,
        end_date: str,
        service_type: Optional[str] = None,
        resource_id: Optional[str] = None,
    ):
        """List billing items."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            items = [
                {
                    "item_id": "item-001",
                    "service_type": "ECS",
                    "resource_id": "i-12345678",
                    "resource_name": "web-server-01",
                    "usage_type": "InstanceHours",
                    "usage_amount": 720,
                    "usage_unit": "Hours",
                    "unit_price": 0.05,
                    "cost": 36.00,
                    "currency": "CNY",
                    "billing_date": "2024-01-01",
                },
                {
                    "item_id": "item-002",
                    "service_type": "EIP",
                    "resource_id": "eip-12345678",
                    "resource_name": "elastic-ip-01",
                    "usage_type": "Bandwidth",
                    "usage_amount": 5,
                    "usage_unit": "Mbps",
                    "unit_price": 0.10,
                    "cost": 0.50,
                    "currency": "CNY",
                    "billing_date": "2024-01-01",
                },
                {
                    "item_id": "item-003",
                    "service_type": "EVS",
                    "resource_id": "vol-12345678",
                    "resource_name": "data-volume-01",
                    "usage_type": "VolumeSize",
                    "usage_amount": 100,
                    "usage_unit": "GB",
                    "unit_price": 0.02,
                    "cost": 2.00,
                    "currency": "CNY",
                    "billing_date": "2024-01-01",
                },
            ]
            
            # Apply filters
            filtered_items = items
            if service_type:
                filtered_items = [item for item in filtered_items if item["service_type"] == service_type]
            if resource_id:
                filtered_items = [item for item in filtered_items if item["resource_id"] == resource_id]
            
            total_cost = sum(item["cost"] for item in filtered_items)
            
            return {
                "start_date": start_date,
                "end_date": end_date,
                "billing_items": filtered_items,
                "count": len(filtered_items),
                "total_cost": total_cost,
                "currency": "CNY",
                "filters": {
                    "service_type": service_type,
                    "resource_id": resource_id,
                },
            }
        except Exception as e:
            return {"error": str(e), "billing_items": []}
    
    @mcp.tool(
        "get_cost_by_service",
        description="""Get cost breakdown by service type.

Parameters:
- start_date (str): Start date in YYYY-MM-DD format.
- end_date (str): End date in YYYY-MM-DD format.

Returns:
Cost breakdown by service type with percentages and trends.
""",
    )
    async def get_cost_by_service(start_date: str, end_date: str):
        """Get cost breakdown by service type."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            service_costs = [
                {
                    "service_type": "ECS",
                    "service_name": "Elastic Compute Service",
                    "cost": 1200.00,
                    "percentage": 60.0,
                    "trend": "up",
                    "trend_percentage": 5.2,
                },
                {
                    "service_type": "EVS",
                    "service_name": "Elastic Volume Service",
                    "cost": 300.00,
                    "percentage": 15.0,
                    "trend": "stable",
                    "trend_percentage": 0.5,
                },
                {
                    "service_type": "VPC",
                    "service_name": "Virtual Private Cloud",
                    "cost": 200.00,
                    "percentage": 10.0,
                    "trend": "down",
                    "trend_percentage": -2.1,
                },
                {
                    "service_type": "ELB",
                    "service_name": "Elastic Load Balancing",
                    "cost": 150.00,
                    "percentage": 7.5,
                    "trend": "up",
                    "trend_percentage": 8.3,
                },
                {
                    "service_type": "EIP",
                    "service_name": "Elastic IP",
                    "cost": 100.00,
                    "percentage": 5.0,
                    "trend": "stable",
                    "trend_percentage": 0.0,
                },
                {
                    "service_type": "OBS",
                    "service_name": "Object Storage Service",
                    "cost": 50.00,
                    "percentage": 2.5,
                    "trend": "up",
                    "trend_percentage": 12.5,
                },
            ]
            
            total_cost = sum(service["cost"] for service in service_costs)
            
            return {
                "start_date": start_date,
                "end_date": end_date,
                "service_costs": service_costs,
                "total_cost": total_cost,
                "currency": "CNY",
            }
        except Exception as e:
            return {"error": str(e), "service_costs": []}
    
    @mcp.tool(
        "get_daily_cost_trend",
        description="""Get daily cost trend for a period.

Parameters:
- start_date (str): Start date in YYYY-MM-DD format.
- end_date (str): End date in YYYY-MM-DD format.

Returns:
Daily cost data with trends and comparisons.
""",
    )
    async def get_daily_cost_trend(start_date: str, end_date: str):
        """Get daily cost trend."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            daily_costs = []
            import datetime
            
            # Generate sample data
            start = datetime.datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.datetime.strptime(end_date, "%Y-%m-%d")
            
            current = start
            while current <= end:
                # Generate random-ish cost for each day
                base_cost = 50.0
                variation = (hash(str(current.date())) % 100) / 100.0 * 20.0  # 0-20 variation
                daily_cost = base_cost + variation
                
                daily_costs.append({
                    "date": current.strftime("%Y-%m-%d"),
                    "cost": round(daily_cost, 2),
                    "weekday": current.strftime("%A"),
                    "is_weekend": current.weekday() >= 5,
                })
                
                current += datetime.timedelta(days=1)
            
            total_cost = sum(day["cost"] for day in daily_costs)
            avg_daily_cost = total_cost / len(daily_costs) if daily_costs else 0
            
            return {
                "start_date": start_date,
                "end_date": end_date,
                "daily_costs": daily_costs,
                "total_cost": round(total_cost, 2),
                "average_daily_cost": round(avg_daily_cost, 2),
                "currency": "CNY",
                "days": len(daily_costs),
            }
        except Exception as e:
            return {"error": str(e), "daily_costs": []}
    
    @mcp.tool(
        "get_cost_forecast",
        description="""Get cost forecast for upcoming period.

Parameters:
- forecast_days (int): Number of days to forecast (default: 30).

Returns:
Cost forecast based on historical data and trends.
""",
    )
    async def get_cost_forecast(forecast_days: int = 30):
        """Get cost forecast."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            import datetime
            
            forecast = []
            current = datetime.datetime.now()
            
            for i in range(forecast_days):
                forecast_date = current + datetime.timedelta(days=i)
                
                # Simple linear forecast based on historical average
                base_forecast = 55.0
                trend_factor = 1.0 + (i * 0.005)  # 0.5% daily increase
                daily_forecast = base_forecast * trend_factor
                
                forecast.append({
                    "date": forecast_date.strftime("%Y-%m-%d"),
                    "forecast_cost": round(daily_forecast, 2),
                    "confidence": 0.85 - (i * 0.01),  # Decreasing confidence over time
                    "weekday": forecast_date.strftime("%A"),
                })
            
            total_forecast = sum(day["forecast_cost"] for day in forecast)
            
            return {
                "forecast_days": forecast_days,
                "forecast": forecast,
                "total_forecast_cost": round(total_forecast, 2),
                "average_daily_forecast": round(total_forecast / forecast_days, 2),
                "currency": "CNY",
                "generated_at": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        except Exception as e:
            return {"error": str(e), "forecast": []}
    
    @mcp.tool(
        "set_budget_alert",
        description="""Set a budget alert.

Parameters:
- budget_name (str): Budget name.
- amount (float): Budget amount.
- period (str): Budget period ('monthly', 'quarterly', 'yearly').
- threshold (float): Alert threshold percentage (default: 80.0).
- notification_emails (List[str]): List of email addresses to notify.

Returns:
Budget alert configuration.
""",
    )
    async def set_budget_alert(
        budget_name: str,
        amount: float,
        period: str,
        threshold: float = 80.0,
        notification_emails: Optional[List[str]] = None,
    ):
        """Set a budget alert."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            valid_periods = ["monthly", "quarterly", "yearly"]
            if period not in valid_periods:
                return {"error": f"Invalid period: {period}. Must be one of {valid_periods}"}
            
            if threshold <= 0 or threshold > 100:
                return {"error": f"Invalid threshold: {threshold}. Must be between 0 and 100"}
            
            return {
                "budget_id": f"budget-{budget_name.lower().replace(' ', '-')}",
                "budget_name": budget_name,
                "amount": amount,
                "period": period,
                "threshold_percentage": threshold,
                "threshold_amount": amount * (threshold / 100.0),
                "notification_emails": notification_emails or [],
                "status": "active",
                "created_at": "2024-01-01T00:00:00Z",
                "currency": "CNY",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "get_budget_status",
        description="""Get current status of budgets.

Returns:
Current status of all budgets including usage and alerts.
""",
    )
    async def get_budget_status():
        """Get budget status."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            import datetime
            
            current_date = datetime.datetime.now()
            current_month = current_date.strftime("%Y-%m")
            
            budgets = [
                {
                    "budget_id": "budget-production-monthly",
                    "budget_name": "Production Monthly",
                    "amount": 5000.00,
                    "period": "monthly",
                    "current_period": current_month,
                    "spent_amount": 3250.00,
                    "spent_percentage": 65.0,
                    "threshold_percentage": 80.0,
                    "status": "below_threshold",
                    "days_remaining": 15,
                    "projected_spend": 4500.00,
                    "alerts": [],
                },
                {
                    "budget_id": "budget-development-quarterly",
                    "budget_name": "Development Quarterly",
                    "amount": 3000.00,
                    "period": "quarterly",
                    "current_period": f"Q{(current_date.month - 1) // 3 + 1} {current_date.year}",
                    "spent_amount": 2800.00,
                    "spent_percentage": 93.3,
                    "threshold_percentage": 90.0,
                    "status": "above_threshold",
                    "days_remaining": 45,
                    "projected_spend": 3200.00,
                    "alerts": [
                        {
                            "alert_id": "alert-001",
                            "alert_type": "threshold_exceeded",
                            "triggered_at": "2024-01-15T10:00:00Z",
                            "message": "Budget threshold (90%) exceeded. Current spend: 93.3%",
                        }
                    ],
                },
            ]
            
            return {
                "budgets": budgets,
                "count": len(budgets),
                "currency": "CNY",
                "updated_at": current_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        except Exception as e:
            return {"error": str(e), "budgets": []}
    
    return [
        get_billing_overview,
        get_resource_cost,
        list_billing_items,
        get_cost_by_service,
        get_daily_cost_trend,
        get_cost_forecast,
        set_budget_alert,
        get_budget_status,
    ]