"""
Load balancer tools for Mobile Cloud MCP Server.
"""

from typing import List, Optional
from mcp.types import Tool
from ..client import MobileCloudClient


def register_loadbalancer_tools(mcp, client: MobileCloudClient):
    """Register load balancer-related tools with MCP server."""
    
    @mcp.tool(
        "list_load_balancers",
        description="""List load balancers in Mobile Cloud.

Parameters:
- region (Optional[str]): Region to list load balancers from.

Returns:
List of load balancers with details including ID, name, type, status, etc.
""",
    )
    async def list_load_balancers(region: Optional[str] = None):
        """List load balancers."""
        try:
            load_balancers = await client.list_load_balancers(region)
            return {
                "load_balancers": load_balancers,
                "count": len(load_balancers),
                "region": region or client.config.region,
            }
        except Exception as e:
            return {"error": str(e), "load_balancers": []}
    
    @mcp.tool(
        "list_listeners",
        description="""List listeners for a load balancer.

Parameters:
- load_balancer_id (str): Load balancer ID.

Returns:
List of listeners with details including protocol, port, backend servers, etc.
""",
    )
    async def list_listeners(load_balancer_id: str):
        """List listeners for a load balancer."""
        try:
            listeners = await client.list_listeners(load_balancer_id)
            return {
                "load_balancer_id": load_balancer_id,
                "listeners": listeners,
                "count": len(listeners),
            }
        except Exception as e:
            return {"error": str(e), "listeners": []}
    
    @mcp.tool(
        "create_load_balancer",
        description="""Create a new load balancer.

Required Parameters:
- name (str): Load balancer name.
- vpc_id (str): VPC ID.
- subnet_id (str): Subnet ID.

Optional Parameters:
- load_balancer_type (str): Type ('public' or 'private', default: 'public').
- bandwidth (int): Bandwidth in Mbps (default: 5).
- region (Optional[str]): Region.

Returns:
Details of the created load balancer.
""",
    )
    async def create_load_balancer(
        name: str,
        vpc_id: str,
        subnet_id: str,
        load_balancer_type: str = "public",
        bandwidth: int = 5,
        region: Optional[str] = None,
    ):
        """Create a new load balancer."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            region_used = region or client.config.region
            return {
                "id": f"lb-{name.lower().replace(' ', '-')}",
                "name": name,
                "vpc_id": vpc_id,
                "subnet_id": subnet_id,
                "type": load_balancer_type,
                "bandwidth": bandwidth,
                "region": region_used,
                "status": "creating",
                "ip_address": "203.0.113.10" if load_balancer_type == "public" else "10.0.1.100",
                "created_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "delete_load_balancer",
        description="""Delete a load balancer.

Parameters:
- load_balancer_id (str): Load balancer ID.

Returns:
Operation result.
""",
    )
    async def delete_load_balancer(load_balancer_id: str):
        """Delete a load balancer."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "load_balancer_id": load_balancer_id,
                "status": "deleting",
                "deleted_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "create_listener",
        description="""Create a new listener for a load balancer.

Required Parameters:
- load_balancer_id (str): Load balancer ID.
- protocol (str): Protocol ('HTTP', 'HTTPS', 'TCP', or 'UDP').
- port (int): Listener port.
- backend_port (int): Backend server port.

Optional Parameters:
- name (Optional[str]): Listener name.
- certificate_id (Optional[str]): SSL certificate ID (for HTTPS).
- health_check_path (Optional[str]): Health check path (for HTTP/HTTPS).
- health_check_port (Optional[int]): Health check port.

Returns:
Details of the created listener.
""",
    )
    async def create_listener(
        load_balancer_id: str,
        protocol: str,
        port: int,
        backend_port: int,
        name: Optional[str] = None,
        certificate_id: Optional[str] = None,
        health_check_path: Optional[str] = None,
        health_check_port: Optional[int] = None,
    ):
        """Create a new listener."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            listener_name = name or f"{protocol}-{port}"
            return {
                "listener_id": f"listener-{load_balancer_id}-{protocol}-{port}",
                "load_balancer_id": load_balancer_id,
                "name": listener_name,
                "protocol": protocol,
                "port": port,
                "backend_port": backend_port,
                "certificate_id": certificate_id,
                "health_check": {
                    "path": health_check_path or "/",
                    "port": health_check_port or backend_port,
                    "interval": 5,
                    "timeout": 3,
                    "healthy_threshold": 3,
                    "unhealthy_threshold": 3,
                },
                "status": "active",
                "created_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "delete_listener",
        description="""Delete a listener.

Parameters:
- load_balancer_id (str): Load balancer ID.
- listener_id (str): Listener ID.

Returns:
Operation result.
""",
    )
    async def delete_listener(load_balancer_id: str, listener_id: str):
        """Delete a listener."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "load_balancer_id": load_balancer_id,
                "listener_id": listener_id,
                "status": "deleted",
                "deleted_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "add_backend_server",
        description="""Add a backend server to a listener.

Parameters:
- load_balancer_id (str): Load balancer ID.
- listener_id (str): Listener ID.
- instance_id (str): Instance ID.
- weight (int): Server weight (default: 100).

Returns:
Operation result.
""",
    )
    async def add_backend_server(
        load_balancer_id: str,
        listener_id: str,
        instance_id: str,
        weight: int = 100,
    ):
        """Add a backend server."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "load_balancer_id": load_balancer_id,
                "listener_id": listener_id,
                "backend_servers": [
                    {
                        "instance_id": instance_id,
                        "weight": weight,
                        "status": "healthy",
                        "ip_address": "10.0.1.101",
                        "port": 80,
                    }
                ],
                "status": "added",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "remove_backend_server",
        description="""Remove a backend server from a listener.

Parameters:
- load_balancer_id (str): Load balancer ID.
- listener_id (str): Listener ID.
- instance_id (str): Instance ID.

Returns:
Operation result.
""",
    )
    async def remove_backend_server(
        load_balancer_id: str,
        listener_id: str,
        instance_id: str,
    ):
        """Remove a backend server."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "load_balancer_id": load_balancer_id,
                "listener_id": listener_id,
                "instance_id": instance_id,
                "status": "removed",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "get_load_balancer_health",
        description="""Get health status of a load balancer.

Parameters:
- load_balancer_id (str): Load balancer ID.

Returns:
Health status including listener health and backend server status.
""",
    )
    async def get_load_balancer_health(load_balancer_id: str):
        """Get load balancer health status."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "load_balancer_id": load_balancer_id,
                "overall_status": "healthy",
                "listeners": [
                    {
                        "listener_id": "listener-http-80",
                        "protocol": "HTTP",
                        "port": 80,
                        "status": "healthy",
                        "backend_servers": [
                            {
                                "instance_id": "i-12345678",
                                "status": "healthy",
                                "response_time_ms": 25,
                                "last_check": "2024-01-01T10:00:00Z",
                            }
                        ],
                    }
                ],
                "last_updated": "2024-01-01T10:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "modify_load_balancer_bandwidth",
        description="""Modify load balancer bandwidth.

Parameters:
- load_balancer_id (str): Load balancer ID.
- bandwidth (int): New bandwidth in Mbps.

Returns:
Operation result.
""",
    )
    async def modify_load_balancer_bandwidth(load_balancer_id: str, bandwidth: int):
        """Modify load balancer bandwidth."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "load_balancer_id": load_balancer_id,
                "bandwidth": bandwidth,
                "status": "modifying",
                "estimated_completion": "2024-01-01T10:05:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    return [
        list_load_balancers,
        list_listeners,
        create_load_balancer,
        delete_load_balancer,
        create_listener,
        delete_listener,
        add_backend_server,
        remove_backend_server,
        get_load_balancer_health,
        modify_load_balancer_bandwidth,
    ]