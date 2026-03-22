"""
Mobile Cloud MCP Server main implementation.
"""

import asyncio
import logging
from typing import List
import mcp.server.stdio
from mcp.server import Server
from mcp.server.models import InitializationOptions

from .config import Config
from .client import MobileCloudClient
from .tools import (
    register_compute_tools,
    register_network_tools,
    register_storage_tools,
    register_loadbalancer_tools,
    register_monitoring_tools,
    register_billing_tools,
)


class MobileCloudMCPServer:
    """Mobile Cloud MCP Server."""
    
    def __init__(self, config: Config):
        """Initialize Mobile Cloud MCP server.
        
        Args:
            config: Mobile Cloud configuration
        """
        self.config = config
        self.client = None
        
        # Setup logging
        self.setup_logging()
        
        # Create MCP server
        self.server = Server("mobile-cloud-mcp-server")
        
        # Register tools
        self.register_tools()
    
    def setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.config.log_level),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )
        self.logger = logging.getLogger(__name__)
    
    async def initialize_client(self):
        """Initialize Mobile Cloud client."""
        if self.client is None:
            self.client = MobileCloudClient(self.config)
            self.logger.info("Mobile Cloud client initialized")
    
    def register_tools(self):
        """Register all MCP tools."""
        @self.server.list_tools()
        async def handle_list_tools() -> List[str]:
            """List available tools."""
            return [
                "list_instances",
                "create_instance",
                "start_instance",
                "stop_instance",
                "reboot_instance",
                "delete_instance",
                "get_instance_details",
                "list_instance_types",
                "list_images",
                "list_vpcs",
                "list_subnets",
                "list_security_groups",
                "list_elastic_ips",
                "allocate_elastic_ip",
                "bind_elastic_ip",
                "unbind_elastic_ip",
                "release_elastic_ip",
                "create_security_group",
                "add_security_group_rule",
                "create_vpc",
                "create_subnet",
                "list_volumes",
                "create_volume",
                "attach_volume",
                "detach_volume",
                "delete_volume",
                "list_buckets",
                "list_objects",
                "create_bucket",
                "delete_bucket",
                "upload_object",
                "download_object",
                "delete_object",
                "get_volume_snapshots",
                "create_volume_snapshot",
                "list_load_balancers",
                "list_listeners",
                "create_load_balancer",
                "delete_load_balancer",
                "create_listener",
                "delete_listener",
                "add_backend_server",
                "remove_backend_server",
                "get_load_balancer_health",
                "modify_load_balancer_bandwidth",
                "get_monitoring_metrics",
                "list_alarms",
                "create_alarm",
                "delete_alarm",
                "get_alarm_history",
                "list_available_metrics",
                "get_resource_status",
                "set_alarm_state",
                "get_billing_overview",
                "get_resource_cost",
                "list_billing_items",
                "get_cost_by_service",
                "get_daily_cost_trend",
                "get_cost_forecast",
                "set_budget_alert",
                "get_budget_status",
            ]
        
        # Register tool implementations
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict) -> dict:
            """Handle tool calls."""
            try:
                # Initialize client if needed
                await self.initialize_client()
                
                # Route to appropriate handler
                if name.startswith("list_instances"):
                    from .tools.compute_tools import list_instances
                    return await list_instances(**arguments)
                elif name.startswith("create_instance"):
                    from .tools.compute_tools import create_instance
                    return await create_instance(**arguments)
                elif name.startswith("start_instance"):
                    from .tools.compute_tools import start_instance
                    return await start_instance(**arguments)
                elif name.startswith("stop_instance"):
                    from .tools.compute_tools import stop_instance
                    return await stop_instance(**arguments)
                elif name.startswith("reboot_instance"):
                    from .tools.compute_tools import reboot_instance
                    return await reboot_instance(**arguments)
                elif name.startswith("delete_instance"):
                    from .tools.compute_tools import delete_instance
                    return await delete_instance(**arguments)
                elif name.startswith("get_instance"):
                    from .tools.compute_tools import get_instance_details
                    return await get_instance_details(**arguments)
                elif name.startswith("list_instance"):
                    from .tools.compute_tools import list_instance_types
                    return await list_instance_types(**arguments)
                elif name.startswith("list_images"):
                    from .tools.compute_tools import list_images
                    return await list_images(**arguments)
                elif name.startswith("list_vpcs"):
                    from .tools.network_tools import list_vpcs
                    return await list_vpcs(**arguments)
                elif name.startswith("list_subnets"):
                    from .tools.network_tools import list_subnets
                    return await list_subnets(**arguments)
                elif name.startswith("list_security"):
                    from .tools.network_tools import list_security_groups
                    return await list_security_groups(**arguments)
                elif name.startswith("list_elastic"):
                    from .tools.network_tools import list_elastic_ips
                    return await list_elastic_ips(**arguments)
                elif name.startswith("allocate_elastic"):
                    from .tools.network_tools import allocate_elastic_ip
                    return await allocate_elastic_ip(**arguments)
                elif name.startswith("bind_elastic"):
                    from .tools.network_tools import bind_elastic_ip
                    return await bind_elastic_ip(**arguments)
                elif name.startswith("unbind_elastic"):
                    from .tools.network_tools import unbind_elastic_ip
                    return await unbind_elastic_ip(**arguments)
                elif name.startswith("release_elastic"):
                    from .tools.network_tools import release_elastic_ip
                    return await release_elastic_ip(**arguments)
                elif name.startswith("create_security"):
                    from .tools.network_tools import create_security_group
                    return await create_security_group(**arguments)
                elif name.startswith("add_security"):
                    from .tools.network_tools import add_security_group_rule
                    return await add_security_group_rule(**arguments)
                elif name.startswith("create_vpc"):
                    from .tools.network_tools import create_vpc
                    return await create_vpc(**arguments)
                elif name.startswith("create_subnet"):
                    from .tools.network_tools import create_subnet
                    return await create_subnet(**arguments)
                elif name.startswith("list_volumes"):
                    from .tools.storage_tools import list_volumes
                    return await list_volumes(**arguments)
                elif name.startswith("create_volume"):
                    from .tools.storage_tools import create_volume
                    return await create_volume(**arguments)
                elif name.startswith("attach_volume"):
                    from .tools.storage_tools import attach_volume
                    return await attach_volume(**arguments)
                elif name.startswith("detach_volume"):
                    from .tools.storage_tools import detach_volume
                    return await detach_volume(**arguments)
                elif name.startswith("delete_volume"):
                    from .tools.storage_tools import delete_volume
                    return await delete_volume(**arguments)
                elif name.startswith("list_buckets"):
                    from .tools.storage_tools import list_buckets
                    return await list_buckets(**arguments)
                elif name.startswith("list_objects"):
                    from .tools.storage_tools import list_objects
                    return await list_objects(**arguments)
                elif name.startswith("create_bucket"):
                    from .tools.storage_tools import create_bucket
                    return await create_bucket(**arguments)
                elif name.startswith("delete_bucket"):
                    from .tools.storage_tools import delete_bucket
                    return await delete_bucket(**arguments)
                elif name.startswith("upload_object"):
                    from .tools.storage_tools import upload_object
                    return await upload_object(**arguments)
                elif name.startswith("download_object"):
                    from .tools.storage_tools import download_object
                    return await download_object(**arguments)
                elif name.startswith("delete_object"):
                    from .tools.storage_tools import delete_object
                    return await delete_object(**arguments)
                elif name.startswith("get_volume_snapshots"):
                    from .tools.storage_tools import get_volume_snapshots
                    return await get_volume_snapshots(**arguments)
                elif name.startswith("create_volume_snapshot"):
                    from .tools.storage_tools import create_volume_snapshot
                    return await create_volume_snapshot(**arguments)
                elif name.startswith("list_load_balancers"):
                    from .tools.loadbalancer_tools import list_load_balancers
                    return await list_load_balancers(**arguments)
                elif name.startswith("list_listeners"):
                    from .tools.loadbalancer_tools import list_listeners
                    return await list_listeners(**arguments)
                elif name.startswith("create_load_balancer"):
                    from .tools.loadbalancer_tools import create_load_balancer
                    return await create_load_balancer(**arguments)
                elif name.startswith("delete_load_balancer"):
                    from .tools.loadbalancer_tools import delete_load_balancer
                    return await delete_load_balancer(**arguments)
                elif name.startswith("create_listener"):
                    from .tools.loadbalancer_tools import create_listener
                    return await create_listener(**arguments)
                elif name.startswith("delete_listener"):
                    from .tools.loadbalancer_tools import delete_listener
                    return await delete_listener(**arguments)
                elif name.startswith("add_backend_server"):
                    from .tools.loadbalancer_tools import add_backend_server
                    return await add_backend_server(**arguments)
                elif name.startswith("remove_backend_server"):
                    from .tools.loadbalancer_tools import remove_backend_server
                    return await remove_backend_server(**arguments)
                elif name.startswith("get_load_balancer_health"):
                    from .tools.loadbalancer_tools import get_load_balancer_health
                    return await get_load_balancer_health(**arguments)
                elif name.startswith("modify_load_balancer"):
                    from .tools.loadbalancer_tools import modify_load_balancer_bandwidth
                    return await modify_load_balancer_bandwidth(**arguments)
                elif name.startswith("get_monitoring_metrics"):
                    from .tools.monitoring_tools import get_monitoring_metrics
                    return await get_monitoring_metrics(**arguments)
                elif name.startswith("list_alarms"):
                    from .tools.monitoring_tools import list_alarms
                    return await list_alarms(**arguments)
                elif name.startswith("create_alarm"):
                    from .tools.monitoring_tools import create_alarm
                    return await create_alarm(**arguments)
                elif name.startswith("delete_alarm"):
                    from .tools.monitoring_tools import delete_alarm
                    return await delete_alarm(**arguments)
                elif name.startswith("get_alarm_history"):
                    from .tools.monitoring_tools import get_alarm_history
                    return await get_alarm_history(**arguments)
                elif name.startswith("list_available_metrics"):
                    from .tools.monitoring_tools import list_available_metrics
                    return await list_available_metrics(**arguments)
                elif name.startswith("get_resource_status"):
                    from .tools.monitoring_tools import get_resource_status
                    return await get_resource_status(**arguments)
                elif name.startswith("set_alarm_state"):
                    from .tools.monitoring_tools import set_alarm_state
                    return await set_alarm_state(**arguments)
                elif name.startswith("get_billing_overview"):
                    from .tools.billing_tools import get_billing_overview
                    return await get_billing_overview(**arguments)
                elif name.startswith("get_resource_cost"):
                    from .tools.billing_tools import get_resource_cost
                    return await get_resource_cost(**arguments)
                elif name.startswith("list_billing_items"):
                    from .tools.billing_tools import list_billing_items
                    return await list_billing_items(**arguments)
                elif name.startswith("get_cost_by_service"):
                    from .tools.billing_tools import get_cost_by_service
                    return await get_cost_by_service(**arguments)
                elif name.startswith("get_daily_cost_trend"):
                    from .tools.billing_tools import get_daily_cost_trend
                    return await get_daily_cost_trend(**arguments)
                elif name.startswith("get_cost_forecast"):
                    from .tools.billing_tools import get_cost_forecast
                    return await get_cost_forecast(**arguments)
                elif name.startswith("set_budget_alert"):
                    from .tools.billing_tools import set_budget_alert
                    return await set_budget_alert(**arguments)
                elif name.startswith("get_budget_status"):
                    from .tools.billing_tools import get_budget_status
                    return await get_budget_status(**arguments)
                else:
                    return {"error": f"Unknown tool: {name}"}
            except Exception as e:
                self.logger.error(f"Error executing tool {name}: {e}")
                return {"error": str(e)}
    
    async def run(self):
        """Run the MCP server."""
        self.logger.info("Starting Mobile Cloud MCP Server")
        
        try:
            # Initialize client
            await self.initialize_client()
            
            # Run server with stdio transport
            async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    InitializationOptions(
                        server_name="mobile-cloud-mcp-server",
                        server_version="0.1.0",
                        capabilities=self.server.get_capabilities(),
                    ),
                )
        except Exception as e:
            self.logger.error(f"Server error: {e}")
            raise
        finally:
            # Cleanup
            if self.client:
                await self.client.close()
            self.logger.info("Mobile Cloud MCP Server stopped")


async def main():
    """Main entry point."""
    try:
        # Load configuration
        config = Config.from_env()
        
        # Create and run server
        server = MobileCloudMCPServer(config)
        await server.run()
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("\nPlease set the following environment variables:")
        print("  MOBILE_CLOUD_ACCESS_KEY_ID - Your Mobile Cloud Access Key ID")
        print("  MOBILE_CLOUD_SECRET_ACCESS_KEY - Your Mobile Cloud Secret Access Key")
        print("\nOptional environment variables:")
        print("  MOBILE_CLOUD_REGION - Region (default: cn-north-1)")
        print("  MOBILE_CLOUD_ENDPOINT - API endpoint (default: https://ecs.10086.cn)")
        print("  MOBILE_CLOUD_PROJECT_ID - Project ID")
        print("  MOBILE_CLOUD_ACCOUNT_ID - Account ID")
        print("  LOG_LEVEL - Log level (default: INFO)")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0