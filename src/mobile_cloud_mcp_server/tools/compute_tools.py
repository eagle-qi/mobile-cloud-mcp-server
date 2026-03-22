"""
Compute tools for Mobile Cloud MCP Server.
"""

from typing import List, Optional
from mcp.types import Tool
from ..client import MobileCloudClient


def register_compute_tools(mcp, client: MobileCloudClient):
    """Register compute-related tools with MCP server."""
    
    @mcp.tool(
        "list_instances",
        description="""List ECS instances in Mobile Cloud.

Parameters:
- region (Optional[str]): Region to list instances from. Defaults to configured region.
- status (Optional[str]): Filter by instance status (e.g., 'Running', 'Stopped', 'Starting', 'Stopping').

Returns:
List of instances with details including ID, name, status, type, IP addresses, etc.
""",
    )
    async def list_instances(region: Optional[str] = None, status: Optional[str] = None):
        """List ECS instances."""
        try:
            instances = await client.list_instances(region, status)
            return {
                "instances": instances,
                "count": len(instances),
                "region": region or client.config.region,
            }
        except Exception as e:
            return {"error": str(e), "instances": []}
    
    @mcp.tool(
        "create_instance",
        description="""Create a new ECS instance in Mobile Cloud.

Required Parameters:
- name (str): Instance name.
- instance_type (str): Instance type (e.g., 'ecs.s1.small', 'ecs.s1.medium').
- image_id (str): Image ID for the instance.
- vpc_id (str): VPC ID.
- subnet_id (str): Subnet ID.
- security_group_id (str): Security group ID.

Optional Parameters:
- key_pair_name (Optional[str]): SSH key pair name for remote access.
- disk_size (int): System disk size in GB (default: 40).
- disk_type (str): Disk type ('SSD' or 'HDD', default: 'SSD').
- zone (Optional[str]): Availability zone.

Returns:
Details of the created instance including instance ID, status, and IP addresses.
""",
    )
    async def create_instance(
        name: str,
        instance_type: str,
        image_id: str,
        vpc_id: str,
        subnet_id: str,
        security_group_id: str,
        key_pair_name: Optional[str] = None,
        disk_size: int = 40,
        disk_type: str = "SSD",
        zone: Optional[str] = None,
    ):
        """Create a new ECS instance."""
        try:
            result = await client.create_instance(
                name=name,
                instance_type=instance_type,
                image_id=image_id,
                vpc_id=vpc_id,
                subnet_id=subnet_id,
                security_group_id=security_group_id,
                key_pair_name=key_pair_name,
                disk_size=disk_size,
                disk_type=disk_type,
                zone=zone,
            )
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "start_instance",
        description="""Start an ECS instance.

Parameters:
- instance_id (str): ID of the instance to start.

Returns:
Operation result with task ID and status.
""",
    )
    async def start_instance(instance_id: str):
        """Start an ECS instance."""
        try:
            result = await client.start_instance(instance_id)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "stop_instance",
        description="""Stop an ECS instance.

Parameters:
- instance_id (str): ID of the instance to stop.
- force (bool): Force stop (default: False).

Returns:
Operation result with task ID and status.
""",
    )
    async def stop_instance(instance_id: str, force: bool = False):
        """Stop an ECS instance."""
        try:
            result = await client.stop_instance(instance_id, force)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "reboot_instance",
        description="""Reboot an ECS instance.

Parameters:
- instance_id (str): ID of the instance to reboot.
- force (bool): Force reboot (default: False).

Returns:
Operation result with task ID and status.
""",
    )
    async def reboot_instance(instance_id: str, force: bool = False):
        """Reboot an ECS instance."""
        try:
            result = await client.reboot_instance(instance_id, force)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "delete_instance",
        description="""Delete an ECS instance.

Parameters:
- instance_id (str): ID of the instance to delete.

Returns:
Operation result with task ID and status.
""",
    )
    async def delete_instance(instance_id: str):
        """Delete an ECS instance."""
        try:
            result = await client.delete_instance(instance_id)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "get_instance_details",
        description="""Get detailed information about an ECS instance.

Parameters:
- instance_id (str): ID of the instance.

Returns:
Detailed instance information including configuration, status, and metrics.
""",
    )
    async def get_instance_details(instance_id: str):
        """Get detailed information about an instance."""
        try:
            # Note: This is a simplified version. In a real implementation,
            # you would call a specific API endpoint for instance details.
            instances = await client.list_instances()
            for instance in instances:
                if instance.get("id") == instance_id or instance.get("instance_id") == instance_id:
                    return instance
            
            return {"error": f"Instance {instance_id} not found"}
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "list_instance_types",
        description="""List available instance types in a region.

Parameters:
- region (Optional[str]): Region to list instance types from.

Returns:
List of available instance types with specifications and pricing.
""",
    )
    async def list_instance_types(region: Optional[str] = None):
        """List available instance types."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            region_used = region or client.config.region
            return {
                "region": region_used,
                "instance_types": [
                    {
                        "type": "ecs.s1.small",
                        "name": "Small Instance",
                        "vcpu": 1,
                        "memory_gb": 2,
                        "storage_gb": 40,
                        "price_per_hour": 0.05,
                    },
                    {
                        "type": "ecs.s1.medium",
                        "name": "Medium Instance",
                        "vcpu": 2,
                        "memory_gb": 4,
                        "storage_gb": 80,
                        "price_per_hour": 0.10,
                    },
                    {
                        "type": "ecs.s1.large",
                        "name": "Large Instance",
                        "vcpu": 4,
                        "memory_gb": 8,
                        "storage_gb": 160,
                        "price_per_hour": 0.20,
                    },
                ],
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "list_images",
        description="""List available images in a region.

Parameters:
- region (Optional[str]): Region to list images from.
- image_type (Optional[str]): Filter by image type (e.g., 'system', 'custom').

Returns:
List of available images with details.
""",
    )
    async def list_images(region: Optional[str] = None, image_type: Optional[str] = None):
        """List available images."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            region_used = region or client.config.region
            return {
                "region": region_used,
                "images": [
                    {
                        "id": "centos-7.9-20240101",
                        "name": "CentOS 7.9",
                        "description": "CentOS 7.9 64-bit",
                        "os_type": "Linux",
                        "os_version": "7.9",
                        "architecture": "x86_64",
                        "size_gb": 20,
                    },
                    {
                        "id": "ubuntu-20.04-20240101",
                        "name": "Ubuntu 20.04",
                        "description": "Ubuntu 20.04 LTS 64-bit",
                        "os_type": "Linux",
                        "os_version": "20.04",
                        "architecture": "x86_64",
                        "size_gb": 25,
                    },
                    {
                        "id": "windows-2022-20240101",
                        "name": "Windows Server 2022",
                        "description": "Windows Server 2022 Datacenter",
                        "os_type": "Windows",
                        "os_version": "2022",
                        "architecture": "x86_64",
                        "size_gb": 40,
                    },
                ],
            }
        except Exception as e:
            return {"error": str(e)}
    
    return [
        list_instances,
        create_instance,
        start_instance,
        stop_instance,
        reboot_instance,
        delete_instance,
        get_instance_details,
        list_instance_types,
        list_images,
    ]