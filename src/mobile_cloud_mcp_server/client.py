"""
Mobile Cloud API client implementation.
"""

import json
import hashlib
import hmac
import base64
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import Config


class MobileCloudClient:
    """Client for Mobile Cloud API."""
    
    def __init__(self, config: Config):
        """Initialize Mobile Cloud client.
        
        Args:
            config: Mobile Cloud configuration
        """
        self.config = config
        self.config.validate()
        
        # Initialize HTTP client
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(timeout=self.config.timeout),
            limits=httpx.Limits(max_keepalive_connections=10, max_connections=100),
        )
        
        # Base headers
        self.base_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    
    def _sign_request(self, method: str, path: str, params: Dict[str, Any] = None, 
                     body: Dict[str, Any] = None) -> Dict[str, str]:
        """Sign request for Mobile Cloud API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            path: API path
            params: Query parameters
            body: Request body
            
        Returns:
            Dictionary of headers to add to request
        """
        # Mobile Cloud uses HMAC-SHA256 signature
        timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        
        # Build canonical string
        canonical_string = f"{method}\n{path}\n{timestamp}\n"
        
        if params:
            # Sort params by key
            sorted_params = sorted(params.items())
            canonical_string += "&".join(f"{k}={v}" for k, v in sorted_params)
        
        if body:
            canonical_string += f"\n{json.dumps(body, separators=(',', ':'))}"
        
        # Calculate signature
        signature = hmac.new(
            self.config.secret_access_key.encode("utf-8"),
            canonical_string.encode("utf-8"),
            hashlib.sha256
        ).digest()
        
        signature_b64 = base64.b64encode(signature).decode("utf-8")
        
        return {
            "X-MobileCloud-AccessKeyId": self.config.access_key_id,
            "X-MobileCloud-Timestamp": timestamp,
            "X-MobileCloud-Signature": signature_b64,
        }
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    async def _request(self, method: str, path: str, params: Dict[str, Any] = None, 
                      body: Dict[str, Any] = None) -> Dict[str, Any]:
        """Make HTTP request to Mobile Cloud API.
        
        Args:
            method: HTTP method
            path: API path
            params: Query parameters
            body: Request body
            
        Returns:
            API response as dictionary
            
        Raises:
            httpx.HTTPError: If request fails
        """
        url = f"{self.config.endpoint}{path}"
        
        # Sign request
        headers = self.base_headers.copy()
        headers.update(self._sign_request(method, path, params, body))
        
        # Add project ID if available
        if self.config.project_id:
            headers["X-MobileCloud-ProjectId"] = self.config.project_id
        
        # Make request
        try:
            if method.upper() == "GET":
                response = await self.client.get(url, params=params, headers=headers)
            elif method.upper() == "POST":
                response = await self.client.post(url, params=params, json=body, headers=headers)
            elif method.upper() == "PUT":
                response = await self.client.put(url, params=params, json=body, headers=headers)
            elif method.upper() == "DELETE":
                response = await self.client.delete(url, params=params, headers=headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            
            # Parse response
            if response.content:
                return response.json()
            return {}
            
        except httpx.HTTPError as e:
            # Log error details
            error_msg = f"HTTP error: {e}"
            if hasattr(e, "response") and e.response:
                error_msg += f", Status: {e.response.status_code}"
                try:
                    error_detail = e.response.json()
                    error_msg += f", Detail: {json.dumps(error_detail)}"
                except:
                    error_msg += f", Body: {e.response.text[:200]}"
            raise httpx.HTTPError(error_msg) from e
    
    # Compute Service Methods
    
    async def list_instances(self, region: Optional[str] = None, 
                           status: Optional[str] = None) -> List[Dict[str, Any]]:
        """List ECS instances.
        
        Args:
            region: Region to list instances from (default: config region)
            status: Filter by instance status
            
        Returns:
            List of instances
        """
        params = {}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        if status:
            params["status"] = status
        
        response = await self._request("GET", "/v1/instances", params=params)
        return response.get("instances", [])
    
    async def create_instance(self, name: str, instance_type: str, image_id: str, 
                            vpc_id: str, subnet_id: str, security_group_id: str,
                            key_pair_name: Optional[str] = None,
                            disk_size: int = 40, disk_type: str = "SSD",
                            zone: Optional[str] = None) -> Dict[str, Any]:
        """Create a new ECS instance.
        
        Args:
            name: Instance name
            instance_type: Instance type (e.g., "ecs.s1.small")
            image_id: Image ID
            vpc_id: VPC ID
            subnet_id: Subnet ID
            security_group_id: Security group ID
            key_pair_name: SSH key pair name (optional)
            disk_size: System disk size in GB
            disk_type: Disk type (SSD, HDD)
            zone: Availability zone
            
        Returns:
            Created instance details
        """
        body = {
            "name": name,
            "instance_type": instance_type,
            "image_id": image_id,
            "vpc_id": vpc_id,
            "subnet_id": subnet_id,
            "security_group_id": security_group_id,
            "system_disk": {
                "size": disk_size,
                "type": disk_type,
            }
        }
        
        if key_pair_name:
            body["key_pair_name"] = key_pair_name
        
        if zone:
            body["zone"] = zone
        else:
            body["region"] = self.config.region
        
        return await self._request("POST", "/v1/instances", body=body)
    
    async def start_instance(self, instance_id: str) -> Dict[str, Any]:
        """Start an ECS instance.
        
        Args:
            instance_id: Instance ID
            
        Returns:
            Operation result
        """
        return await self._request("POST", f"/v1/instances/{instance_id}/start")
    
    async def stop_instance(self, instance_id: str, force: bool = False) -> Dict[str, Any]:
        """Stop an ECS instance.
        
        Args:
            instance_id: Instance ID
            force: Force stop
            
        Returns:
            Operation result
        """
        body = {"force": force}
        return await self._request("POST", f"/v1/instances/{instance_id}/stop", body=body)
    
    async def reboot_instance(self, instance_id: str, force: bool = False) -> Dict[str, Any]:
        """Reboot an ECS instance.
        
        Args:
            instance_id: Instance ID
            force: Force reboot
            
        Returns:
            Operation result
        """
        body = {"force": force}
        return await self._request("POST", f"/v1/instances/{instance_id}/reboot", body=body)
    
    async def delete_instance(self, instance_id: str) -> Dict[str, Any]:
        """Delete an ECS instance.
        
        Args:
            instance_id: Instance ID
            
        Returns:
            Operation result
        """
        return await self._request("DELETE", f"/v1/instances/{instance_id}")
    
    # Network Service Methods
    
    async def list_vpcs(self, region: Optional[str] = None) -> List[Dict[str, Any]]:
        """List VPCs.
        
        Args:
            region: Region to list VPCs from (default: config region)
            
        Returns:
            List of VPCs
        """
        params = {}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        response = await self._request("GET", "/v1/vpcs", params=params)
        return response.get("vpcs", [])
    
    async def list_subnets(self, vpc_id: str, region: Optional[str] = None) -> List[Dict[str, Any]]:
        """List subnets in a VPC.
        
        Args:
            vpc_id: VPC ID
            region: Region (default: config region)
            
        Returns:
            List of subnets
        """
        params = {"vpc_id": vpc_id}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        response = await self._request("GET", "/v1/subnets", params=params)
        return response.get("subnets", [])
    
    async def list_security_groups(self, vpc_id: str, region: Optional[str] = None) -> List[Dict[str, Any]]:
        """List security groups.
        
        Args:
            vpc_id: VPC ID
            region: Region (default: config region)
            
        Returns:
            List of security groups
        """
        params = {"vpc_id": vpc_id}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        response = await self._request("GET", "/v1/security-groups", params=params)
        return response.get("security_groups", [])
    
    async def list_elastic_ips(self, region: Optional[str] = None) -> List[Dict[str, Any]]:
        """List elastic IPs.
        
        Args:
            region: Region (default: config region)
            
        Returns:
            List of elastic IPs
        """
        params = {}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        response = await self._request("GET", "/v1/elastic-ips", params=params)
        return response.get("elastic_ips", [])
    
    async def allocate_elastic_ip(self, bandwidth: int = 5, 
                                charge_type: str = "PostPaid") -> Dict[str, Any]:
        """Allocate a new elastic IP.
        
        Args:
            bandwidth: Bandwidth in Mbps
            charge_type: Charge type (PostPaid, PrePaid)
            
        Returns:
            Allocated elastic IP details
        """
        body = {
            "bandwidth": bandwidth,
            "charge_type": charge_type,
            "region": self.config.region,
        }
        
        return await self._request("POST", "/v1/elastic-ips", body=body)
    
    async def bind_elastic_ip(self, elastic_ip_id: str, instance_id: str) -> Dict[str, Any]:
        """Bind elastic IP to instance.
        
        Args:
            elastic_ip_id: Elastic IP ID
            instance_id: Instance ID
            
        Returns:
            Operation result
        """
        body = {
            "instance_id": instance_id,
        }
        
        return await self._request("POST", f"/v1/elastic-ips/{elastic_ip_id}/bind", body=body)
    
    async def unbind_elastic_ip(self, elastic_ip_id: str) -> Dict[str, Any]:
        """Unbind elastic IP from instance.
        
        Args:
            elastic_ip_id: Elastic IP ID
            
        Returns:
            Operation result
        """
        return await self._request("POST", f"/v1/elastic-ips/{elastic_ip_id}/unbind")
    
    async def release_elastic_ip(self, elastic_ip_id: str) -> Dict[str, Any]:
        """Release elastic IP.
        
        Args:
            elastic_ip_id: Elastic IP ID
            
        Returns:
            Operation result
        """
        return await self._request("DELETE", f"/v1/elastic-ips/{elastic_ip_id}")
    
    # Storage Service Methods
    
    async def list_volumes(self, region: Optional[str] = None, 
                         instance_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List cloud volumes.
        
        Args:
            region: Region (default: config region)
            instance_id: Filter by attached instance ID
            
        Returns:
            List of volumes
        """
        params = {}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        if instance_id:
            params["instance_id"] = instance_id
        
        response = await self._request("GET", "/v1/volumes", params=params)
        return response.get("volumes", [])
    
    async def create_volume(self, name: str, size: int, volume_type: str = "SSD",
                          zone: Optional[str] = None) -> Dict[str, Any]:
        """Create a new cloud volume.
        
        Args:
            name: Volume name
            size: Volume size in GB
            volume_type: Volume type (SSD, HDD, ESSD)
            zone: Availability zone
            
        Returns:
            Created volume details
        """
        body = {
            "name": name,
            "size": size,
            "type": volume_type,
            "region": self.config.region,
        }
        
        if zone:
            body["zone"] = zone
        
        return await self._request("POST", "/v1/volumes", body=body)
    
    async def attach_volume(self, volume_id: str, instance_id: str, 
                          device: Optional[str] = None) -> Dict[str, Any]:
        """Attach volume to instance.
        
        Args:
            volume_id: Volume ID
            instance_id: Instance ID
            device: Device name (e.g., "/dev/vdb")
            
        Returns:
            Operation result
        """
        body = {"instance_id": instance_id}
        if device:
            body["device"] = device
        
        return await self._request("POST", f"/v1/volumes/{volume_id}/attach", body=body)
    
    async def detach_volume(self, volume_id: str, instance_id: str) -> Dict[str, Any]:
        """Detach volume from instance.
        
        Args:
            volume_id: Volume ID
            instance_id: Instance ID
            
        Returns:
            Operation result
        """
        body = {"instance_id": instance_id}
        return await self._request("POST", f"/v1/volumes/{volume_id}/detach", body=body)
    
    async def delete_volume(self, volume_id: str) -> Dict[str, Any]:
        """Delete cloud volume.
        
        Args:
            volume_id: Volume ID
            
        Returns:
            Operation result
        """
        return await self._request("DELETE", f"/v1/volumes/{volume_id}")
    
    # Object Storage Methods
    
    async def list_buckets(self) -> List[Dict[str, Any]]:
        """List object storage buckets.
        
        Returns:
            List of buckets
        """
        response = await self._request("GET", "/v1/buckets")
        return response.get("buckets", [])
    
    async def list_objects(self, bucket_name: str, prefix: Optional[str] = None,
                          max_keys: int = 100) -> List[Dict[str, Any]]:
        """List objects in a bucket.
        
        Args:
            bucket_name: Bucket name
            prefix: Object key prefix
            max_keys: Maximum number of objects to return
            
        Returns:
            List of objects
        """
        params = {"max_keys": max_keys}
        if prefix:
            params["prefix"] = prefix
        
        response = await self._request("GET", f"/v1/buckets/{bucket_name}/objects", params=params)
        return response.get("objects", [])
    
    # Load Balancer Methods
    
    async def list_load_balancers(self, region: Optional[str] = None) -> List[Dict[str, Any]]:
        """List load balancers.
        
        Args:
            region: Region (default: config region)
            
        Returns:
            List of load balancers
        """
        params = {}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        response = await self._request("GET", "/v1/load-balancers", params=params)
        return response.get("load_balancers", [])
    
    async def list_listeners(self, load_balancer_id: str) -> List[Dict[str, Any]]:
        """List listeners for a load balancer.
        
        Args:
            load_balancer_id: Load balancer ID
            
        Returns:
            List of listeners
        """
        response = await self._request("GET", f"/v1/load-balancers/{load_balancer_id}/listeners")
        return response.get("listeners", [])
    
    # Monitoring Methods
    
    async def get_monitoring_metrics(self, resource_id: str, resource_type: str,
                                   metric_name: str, start_time: str, end_time: str,
                                   period: int = 300) -> List[Dict[str, Any]]:
        """Get monitoring metrics.
        
        Args:
            resource_id: Resource ID
            resource_type: Resource type (instance, volume, etc.)
            metric_name: Metric name
            start_time: Start time in ISO format
            end_time: End time in ISO format
            period: Data point period in seconds
            
        Returns:
            List of metric data points
        """
        params = {
            "resource_id": resource_id,
            "resource_type": resource_type,
            "metric_name": metric_name,
            "start_time": start_time,
            "end_time": end_time,
            "period": period,
        }
        
        response = await self._request("GET", "/v1/monitoring/metrics", params=params)
        return response.get("datapoints", [])
    
    async def list_alarms(self, region: Optional[str] = None) -> List[Dict[str, Any]]:
        """List alarm rules.
        
        Args:
            region: Region (default: config region)
            
        Returns:
            List of alarm rules
        """
        params = {}
        if region:
            params["region"] = region
        else:
            params["region"] = self.config.region
        
        response = await self._request("GET", "/v1/alarms", params=params)
        return response.get("alarms", [])
    
    # Billing Methods
    
    async def get_billing_overview(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """Get billing overview.
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Billing overview
        """
        params = {
            "start_date": start_date,
            "end_date": end_date,
        }
        
        return await self._request("GET", "/v1/billing/overview", params=params)
    
    async def get_resource_cost(self, resource_type: str, resource_id: str,
                              start_date: str, end_date: str) -> Dict[str, Any]:
        """Get cost for specific resource.
        
        Args:
            resource_type: Resource type
            resource_id: Resource ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Resource cost details
        """
        params = {
            "resource_type": resource_type,
            "resource_id": resource_id,
            "start_date": start_date,
            "end_date": end_date,
        }
        
        return await self._request("GET", "/v1/billing/resource-cost", params=params)
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()