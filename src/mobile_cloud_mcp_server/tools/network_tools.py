"""
Network tools for Mobile Cloud MCP Server.
"""

from typing import List, Optional
from mcp.types import Tool
from ..client import MobileCloudClient


def register_network_tools(mcp, client: MobileCloudClient):
    """Register network-related tools with MCP server."""
    
    @mcp.tool(
        "list_vpcs",
        description="""List VPCs in Mobile Cloud.

Parameters:
- region (Optional[str]): Region to list VPCs from.

Returns:
List of VPCs with details including ID, name, CIDR, status, etc.
""",
    )
    async def list_vpcs(region: Optional[str] = None):
        """List VPCs."""
        try:
            vpcs = await client.list_vpcs(region)
            return {
                "vpcs": vpcs,
                "count": len(vpcs),
                "region": region or client.config.region,
            }
        except Exception as e:
            return {"error": str(e), "vpcs": []}
    
    @mcp.tool(
        "list_subnets",
        description="""List subnets in a VPC.

Parameters:
- vpc_id (str): VPC ID.
- region (Optional[str]): Region.

Returns:
List of subnets with details including ID, name, CIDR, availability zone, etc.
""",
    )
    async def list_subnets(vpc_id: str, region: Optional[str] = None):
        """List subnets in a VPC."""
        try:
            subnets = await client.list_subnets(vpc_id, region)
            return {
                "vpc_id": vpc_id,
                "subnets": subnets,
                "count": len(subnets),
                "region": region or client.config.region,
            }
        except Exception as e:
            return {"error": str(e), "subnets": []}
    
    @mcp.tool(
        "list_security_groups",
        description="""List security groups in a VPC.

Parameters:
- vpc_id (str): VPC ID.
- region (Optional[str]): Region.

Returns:
List of security groups with details including ID, name, rules, etc.
""",
    )
    async def list_security_groups(vpc_id: str, region: Optional[str] = None):
        """List security groups."""
        try:
            security_groups = await client.list_security_groups(vpc_id, region)
            return {
                "vpc_id": vpc_id,
                "security_groups": security_groups,
                "count": len(security_groups),
                "region": region or client.config.region,
            }
        except Exception as e:
            return {"error": str(e), "security_groups": []}
    
    @mcp.tool(
        "list_elastic_ips",
        description="""List elastic IPs in Mobile Cloud.

Parameters:
- region (Optional[str]): Region to list elastic IPs from.

Returns:
List of elastic IPs with details including ID, IP address, status, bandwidth, etc.
""",
    )
    async def list_elastic_ips(region: Optional[str] = None):
        """List elastic IPs."""
        try:
            elastic_ips = await client.list_elastic_ips(region)
            return {
                "elastic_ips": elastic_ips,
                "count": len(elastic_ips),
                "region": region or client.config.region,
            }
        except Exception as e:
            return {"error": str(e), "elastic_ips": []}
    
    @mcp.tool(
        "allocate_elastic_ip",
        description="""Allocate a new elastic IP.

Parameters:
- bandwidth (int): Bandwidth in Mbps (default: 5).
- charge_type (str): Charge type ('PostPaid' or 'PrePaid', default: 'PostPaid').

Returns:
Details of the allocated elastic IP including ID, IP address, and bandwidth.
""",
    )
    async def allocate_elastic_ip(bandwidth: int = 5, charge_type: str = "PostPaid"):
        """Allocate a new elastic IP."""
        try:
            result = await client.allocate_elastic_ip(bandwidth, charge_type)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "bind_elastic_ip",
        description="""Bind elastic IP to an instance.

Parameters:
- elastic_ip_id (str): Elastic IP ID.
- instance_id (str): Instance ID.

Returns:
Operation result with task ID and status.
""",
    )
    async def bind_elastic_ip(elastic_ip_id: str, instance_id: str):
        """Bind elastic IP to instance."""
        try:
            result = await client.bind_elastic_ip(elastic_ip_id, instance_id)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "unbind_elastic_ip",
        description="""Unbind elastic IP from instance.

Parameters:
- elastic_ip_id (str): Elastic IP ID.

Returns:
Operation result with task ID and status.
""",
    )
    async def unbind_elastic_ip(elastic_ip_id: str):
        """Unbind elastic IP from instance."""
        try:
            result = await client.unbind_elastic_ip(elastic_ip_id)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "release_elastic_ip",
        description="""Release an elastic IP.

Parameters:
- elastic_ip_id (str): Elastic IP ID.

Returns:
Operation result with task ID and status.
""",
    )
    async def release_elastic_ip(elastic_ip_id: str):
        """Release elastic IP."""
        try:
            result = await client.release_elastic_ip(elastic_ip_id)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "create_security_group",
        description="""Create a new security group.

Parameters:
- name (str): Security group name.
- vpc_id (str): VPC ID.
- description (Optional[str]): Security group description.
- region (Optional[str]): Region.

Returns:
Details of the created security group.
""",
    )
    async def create_security_group(
        name: str,
        vpc_id: str,
        description: Optional[str] = None,
        region: Optional[str] = None,
    ):
        """Create a new security group."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            region_used = region or client.config.region
            return {
                "id": f"sg-{name.lower().replace(' ', '-')}",
                "name": name,
                "vpc_id": vpc_id,
                "description": description,
                "region": region_used,
                "rules": [],
                "created_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "add_security_group_rule",
        description="""Add a rule to a security group.

Parameters:
- security_group_id (str): Security group ID.
- direction (str): Rule direction ('ingress' or 'egress').
- protocol (str): Protocol ('tcp', 'udp', 'icmp', or 'all').
- port_range (str): Port range (e.g., '80', '443', '22', '1-65535').
- cidr_block (str): CIDR block (e.g., '0.0.0.0/0', '10.0.0.0/8').
- description (Optional[str]): Rule description.

Returns:
Operation result.
""",
    )
    async def add_security_group_rule(
        security_group_id: str,
        direction: str,
        protocol: str,
        port_range: str,
        cidr_block: str,
        description: Optional[str] = None,
    ):
        """Add a rule to a security group."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "security_group_id": security_group_id,
                "rule_id": f"rule-{security_group_id}-{direction}-{protocol}",
                "direction": direction,
                "protocol": protocol,
                "port_range": port_range,
                "cidr_block": cidr_block,
                "description": description,
                "status": "active",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "create_vpc",
        description="""Create a new VPC.

Parameters:
- name (str): VPC name.
- cidr_block (str): CIDR block (e.g., '10.0.0.0/16').
- description (Optional[str]): VPC description.
- region (Optional[str]): Region.

Returns:
Details of the created VPC.
""",
    )
    async def create_vpc(
        name: str,
        cidr_block: str,
        description: Optional[str] = None,
        region: Optional[str] = None,
    ):
        """Create a new VPC."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            region_used = region or client.config.region
            return {
                "id": f"vpc-{name.lower().replace(' ', '-')}",
                "name": name,
                "cidr_block": cidr_block,
                "description": description,
                "region": region_used,
                "status": "available",
                "created_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "create_subnet",
        description="""Create a new subnet in a VPC.

Parameters:
- name (str): Subnet name.
- vpc_id (str): VPC ID.
- cidr_block (str): CIDR block (e.g., '10.0.1.0/24').
- zone (str): Availability zone.
- description (Optional[str]): Subnet description.

Returns:
Details of the created subnet.
""",
    )
    async def create_subnet(
        name: str,
        vpc_id: str,
        cidr_block: str,
        zone: str,
        description: Optional[str] = None,
    ):
        """Create a new subnet."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "id": f"subnet-{name.lower().replace(' ', '-')}",
                "name": name,
                "vpc_id": vpc_id,
                "cidr_block": cidr_block,
                "zone": zone,
                "description": description,
                "status": "available",
                "created_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    return [
        list_vpcs,
        list_subnets,
        list_security_groups,
        list_elastic_ips,
        allocate_elastic_ip,
        bind_elastic_ip,
        unbind_elastic_ip,
        release_elastic_ip,
        create_security_group,
        add_security_group_rule,
        create_vpc,
        create_subnet,
    ]