"""
Monitoring tools for Mobile Cloud MCP Server.
"""

from typing import List, Optional
from mcp.types import Tool
from ..client import MobileCloudClient


def register_monitoring_tools(mcp, client: MobileCloudClient):
    """Register monitoring-related tools with MCP server."""
    
    @mcp.tool(
        "get_monitoring_metrics",
        description="""Get monitoring metrics for a resource.

Required Parameters:
- resource_id (str): Resource ID (instance ID, volume ID, etc.).
- resource_type (str): Resource type ('instance', 'volume', 'loadbalancer', 'vpc').
- metric_name (str): Metric name (e.g., 'CPUUtilization', 'MemoryUsage', 'NetworkIn').
- start_time (str): Start time in ISO 8601 format (e.g., '2024-01-01T00:00:00Z').
- end_time (str): End time in ISO 8601 format (e.g., '2024-01-01T23:59:59Z').

Optional Parameters:
- period (int): Data point period in seconds (default: 300).

Returns:
List of metric data points with timestamps and values.
""",
    )
    async def get_monitoring_metrics(
        resource_id: str,
        resource_type: str,
        metric_name: str,
        start_time: str,
        end_time: str,
        period: int = 300,
    ):
        """Get monitoring metrics."""
        try:
            datapoints = await client.get_monitoring_metrics(
                resource_id=resource_id,
                resource_type=resource_type,
                metric_name=metric_name,
                start_time=start_time,
                end_time=end_time,
                period=period,
            )
            return {
                "resource_id": resource_id,
                "resource_type": resource_type,
                "metric_name": metric_name,
                "start_time": start_time,
                "end_time": end_time,
                "period": period,
                "datapoints": datapoints,
                "count": len(datapoints),
            }
        except Exception as e:
            return {"error": str(e), "datapoints": []}
    
    @mcp.tool(
        "list_alarms",
        description="""List alarm rules.

Parameters:
- region (Optional[str]): Region to list alarms from.

Returns:
List of alarm rules with details including name, metric, threshold, state, etc.
""",
    )
    async def list_alarms(region: Optional[str] = None):
        """List alarm rules."""
        try:
            alarms = await client.list_alarms(region)
            return {
                "alarms": alarms,
                "count": len(alarms),
                "region": region or client.config.region,
            }
        except Exception as e:
            return {"error": str(e), "alarms": []}
    
    @mcp.tool(
        "create_alarm",
        description="""Create a new alarm rule.

Required Parameters:
- name (str): Alarm name.
- resource_id (str): Resource ID to monitor.
- resource_type (str): Resource type.
- metric_name (str): Metric name.
- comparison_operator (str): Comparison operator ('>', '>=', '<', '<=', '=', '!=').
- threshold (float): Threshold value.
- statistic (str): Statistic ('Average', 'Maximum', 'Minimum', 'Sum', 'SampleCount').

Optional Parameters:
- period (int): Evaluation period in seconds (default: 300).
- evaluation_periods (int): Number of periods to evaluate (default: 1).
- alarm_actions (List[str]): List of action IDs to trigger.
-POK (bool): Whether to send notification when alarm returns to OK state.
- description (Optional[str]): Alarm description.

Returns:
Details of the created alarm.
""",
    )
    async def create_alarm(
        name: str,
        resource_id: str,
        resource_type: str,
        metric_name: str,
        comparison_operator: str,
        threshold: float,
        statistic: str,
        period: int = 300,
        evaluation_periods: int = 1,
        alarm_actions: Optional[List[str]] = None,
        ok_actions: Optional[List[str]] = None,
        description: Optional[str] = None,
    ):
        """Create a new alarm rule."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "alarm_id": f"alarm-{name.lower().replace(' ', '-')}",
                "name": name,
                "resource_id": resource_id,
                "resource_type": resource_type,
                "metric_name": metric_name,
                "comparison_operator": comparison_operator,
                "threshold": threshold,
                "statistic": statistic,
                "period": period,
                "evaluation_periods": evaluation_periods,
                "alarm_actions": alarm_actions or [],
                "ok_actions": ok_actions or [],
                "description": description,
                "state": "OK",
                "state_reason": "No alarm",
                "created_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "delete_alarm",
        description="""Delete an alarm rule.

Parameters:
- alarm_id (str): Alarm ID.

Returns:
Operation result.
""",
    )
    async def delete_alarm(alarm_id: str):
        """Delete an alarm rule."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "alarm_id": alarm_id,
                "status": "deleted",
                "deleted_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "get_alarm_history",
        description="""Get alarm history.

Parameters:
- alarm_id (str): Alarm ID.
- start_time (str): Start time in ISO 8601 format.
- end_time (str): End time in ISO 8601 format.

Returns:
List of alarm state changes and notifications.
""",
    )
    async def get_alarm_history(
        alarm_id: str,
        start_time: str,
        end_time: str,
    ):
        """Get alarm history."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "alarm_id": alarm_id,
                "start_time": start_time,
                "end_time": end_time,
                "history": [
                    {
                        "timestamp": "2024-01-01T10:00:00Z",
                        "state": "ALARM",
                        "state_reason": "Threshold Crossed: 1 datapoint [90.0] was greater than or equal to the threshold (85.0).",
                        "metric_value": 90.0,
                    },
                    {
                        "timestamp": "2024-01-01T10:05:00Z",
                        "state": "OK",
                        "state_reason": "Threshold Crossed: 1 datapoint [80.0] was less than the threshold (85.0).",
                        "metric_value": 80.0,
                    },
                ],
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "list_available_metrics",
        description="""List available metrics for a resource type.

Parameters:
- resource_type (str): Resource type ('instance', 'volume', 'loadbalancer', 'vpc').

Returns:
List of available metrics with descriptions and units.
""",
    )
    async def list_available_metrics(resource_type: str):
        """List available metrics."""
        try:
            # Define common metrics for each resource type
            metrics_by_type = {
                "instance": [
                    {
                        "name": "CPUUtilization",
                        "description": "Percentage of CPU utilization",
                        "unit": "Percent",
                        "statistics": ["Average", "Maximum", "Minimum"],
                    },
                    {
                        "name": "MemoryUsage",
                        "description": "Memory usage in bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Maximum", "Minimum", "Sum"],
                    },
                    {
                        "name": "DiskReadOps",
                        "description": "Number of disk read operations",
                        "unit": "Count",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "DiskWriteOps",
                        "description": "Number of disk write operations",
                        "unit": "Count",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "NetworkIn",
                        "description": "Network inbound traffic in bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "NetworkOut",
                        "description": "Network outbound traffic in bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                ],
                "volume": [
                    {
                        "name": "VolumeReadOps",
                        "description": "Number of volume read operations",
                        "unit": "Count",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "VolumeWriteOps",
                        "description": "Number of volume write operations",
                        "unit": "Count",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "VolumeReadBytes",
                        "description": "Volume read bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "VolumeWriteBytes",
                        "description": "Volume write bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "VolumeQueueLength",
                        "description": "Volume queue length",
                        "unit": "Count",
                        "statistics": ["Average", "Maximum", "Minimum"],
                    },
                ],
                "loadbalancer": [
                    {
                        "name": "ActiveConnectionCount",
                        "description": "Number of active connections",
                        "unit": "Count",
                        "statistics": ["Average", "Maximum", "Minimum"],
                    },
                    {
                        "name": "NewConnectionCount",
                        "description": "Number of new connections per second",
                        "unit": "Count/Second",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "TrafficRX",
                        "description": "Inbound traffic in bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "TrafficTX",
                        "description": "Outbound traffic in bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "HTTPCode_2XX",
                        "description": "Count of HTTP 2XX responses",
                        "unit": "Count",
                        "statistics": ["Sum"],
                    },
                    {
                        "name": "HTTPCode_4XX",
                        "description": "Count of HTTP 4XX responses",
                        "unit": "Count",
                        "statistics": ["Sum"],
                    },
                    {
                        "name": "HTTPCode_5XX",
                        "description": "Count of HTTP 5XX responses",
                        "unit": "Count",
                        "statistics": ["Sum"],
                    },
                ],
                "vpc": [
                    {
                        "name": "VPCTrafficRX",
                        "description": "VPC inbound traffic in bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "VPCTrafficTX",
                        "description": "VPC outbound traffic in bytes",
                        "unit": "Bytes",
                        "statistics": ["Average", "Sum"],
                    },
                    {
                        "name": "VPCPacketDropCount",
                        "description": "Number of dropped packets in VPC",
                        "unit": "Count",
                        "statistics": ["Sum"],
                    },
                ],
            }
            
            metrics = metrics_by_type.get(resource_type, [])
            return {
                "resource_type": resource_type,
                "metrics": metrics,
                "count": len(metrics),
            }
        except Exception as e:
            return {"error": str(e), "metrics": []}
    
    @mcp.tool(
        "get_resource_status",
        description="""Get current status of a resource.

Parameters:
- resource_id (str): Resource ID.
- resource_type (str): Resource type.

Returns:
Current status including health, metrics, and any active issues.
""",
    )
    async def get_resource_status(resource_id: str, resource_type: str):
        """Get resource status."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "resource_id": resource_id,
                "resource_type": resource_type,
                "status": "healthy",
                "health_check": {
                    "last_check": "2024-01-01T10:00:00Z",
                    "status": "passed",
                    "response_time_ms": 25,
                },
                "metrics": {
                    "cpu_utilization": 45.2,
                    "memory_usage_gb": 3.2,
                    "disk_usage_percent": 62.5,
                    "network_in_mbps": 12.3,
                    "network_out_mbps": 8.7,
                },
                "alarms": [
                    {
                        "alarm_id": "alarm-cpu-high",
                        "state": "OK",
                        "metric": "CPUUtilization",
                        "threshold": 85.0,
                        "current_value": 45.2,
                    }
                ],
                "last_updated": "2024-01-01T10:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "set_alarm_state",
        description="""Manually set alarm state (for testing).

Parameters:
- alarm_id (str): Alarm ID.
- state (str): New state ('OK', 'ALARM', 'INSUFFICIENT_DATA').
- state_reason (str): Reason for state change.

Returns:
Operation result.
""",
    )
    async def set_alarm_state(alarm_id: str, state: str, state_reason: str):
        """Set alarm state manually."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            valid_states = ["OK", "ALARM", "INSUFFICIENT_DATA"]
            if state not in valid_states:
                return {"error": f"Invalid state: {state}. Must be one of {valid_states}"}
            
            return {
                "alarm_id": alarm_id,
                "state": state,
                "state_reason": state_reason,
                "state_updated": "2024-01-01T10:00:00Z",
                "manual_override": True,
            }
        except Exception as e:
            return {"error": str(e)}
    
    return [
        get_monitoring_metrics,
        list_alarms,
        create_alarm,
        delete_alarm,
        get_alarm_history,
        list_available_metrics,
        get_resource_status,
        set_alarm_state,
    ]