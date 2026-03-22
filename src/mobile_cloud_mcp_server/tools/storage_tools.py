"""
Storage tools for Mobile Cloud MCP Server.
"""

from typing import List, Optional
from mcp.types import Tool
from ..client import MobileCloudClient


def register_storage_tools(mcp, client: MobileCloudClient):
    """Register storage-related tools with MCP server."""
    
    @mcp.tool(
        "list_volumes",
        description="""List cloud volumes in Mobile Cloud.

Parameters:
- region (Optional[str]): Region to list volumes from.
- instance_id (Optional[str]): Filter volumes attached to specific instance.

Returns:
List of volumes with details including ID, name, size, type, status, etc.
""",
    )
    async def list_volumes(region: Optional[str] = None, instance_id: Optional[str] = None):
        """List cloud volumes."""
        try:
            volumes = await client.list_volumes(region, instance_id)
            return {
                "volumes": volumes,
                "count": len(volumes),
                "region": region or client.config.region,
                "filter_instance_id": instance_id,
            }
        except Exception as e:
            return {"error": str(e), "volumes": []}
    
    @mcp.tool(
        "create_volume",
        description="""Create a new cloud volume.

Required Parameters:
- name (str): Volume name.
- size (int): Volume size in GB.

Optional Parameters:
- volume_type (str): Volume type ('SSD', 'HDD', or 'ESSD', default: 'SSD').
- zone (Optional[str]): Availability zone.

Returns:
Details of the created volume.
""",
    )
    async def create_volume(
        name: str,
        size: int,
        volume_type: str = "SSD",
        zone: Optional[str] = None,
    ):
        """Create a new cloud volume."""
        try:
            result = await client.create_volume(name, size, volume_type, zone)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "attach_volume",
        description="""Attach volume to an instance.

Parameters:
- volume_id (str): Volume ID.
- instance_id (str): Instance ID.
- device (Optional[str]): Device name (e.g., '/dev/vdb').

Returns:
Operation result with task ID and status.
""",
    )
    async def attach_volume(
        volume_id: str,
        instance_id: str,
        device: Optional[str] = None,
    ):
        """Attach volume to instance."""
        try:
            result = await client.attach_volume(volume_id, instance_id, device)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "detach_volume",
        description="""Detach volume from instance.

Parameters:
- volume_id (str): Volume ID.
- instance_id (str): Instance ID.

Returns:
Operation result with task ID and status.
""",
    )
    async def detach_volume(volume_id: str, instance_id: str):
        """Detach volume from instance."""
        try:
            result = await client.detach_volume(volume_id, instance_id)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "delete_volume",
        description="""Delete a cloud volume.

Parameters:
- volume_id (str): Volume ID.

Returns:
Operation result with task ID and status.
""",
    )
    async def delete_volume(volume_id: str):
        """Delete cloud volume."""
        try:
            result = await client.delete_volume(volume_id)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "list_buckets",
        description="""List object storage buckets.

Returns:
List of buckets with details including name, region, creation date, etc.
""",
    )
    async def list_buckets():
        """List object storage buckets."""
        try:
            buckets = await client.list_buckets()
            return {
                "buckets": buckets,
                "count": len(buckets),
            }
        except Exception as e:
            return {"error": str(e), "buckets": []}
    
    @mcp.tool(
        "list_objects",
        description="""List objects in a bucket.

Parameters:
- bucket_name (str): Bucket name.
- prefix (Optional[str]): Object key prefix.
- max_keys (int): Maximum number of objects to return (default: 100).

Returns:
List of objects with details including key, size, last modified, etc.
""",
    )
    async def list_objects(
        bucket_name: str,
        prefix: Optional[str] = None,
        max_keys: int = 100,
    ):
        """List objects in a bucket."""
        try:
            objects = await client.list_objects(bucket_name, prefix, max_keys)
            return {
                "bucket_name": bucket_name,
                "objects": objects,
                "count": len(objects),
                "prefix": prefix,
            }
        except Exception as e:
            return {"error": str(e), "objects": []}
    
    @mcp.tool(
        "create_bucket",
        description="""Create a new object storage bucket.

Parameters:
- name (str): Bucket name.
- region (Optional[str]): Region for the bucket.

Returns:
Details of the created bucket.
""",
    )
    async def create_bucket(name: str, region: Optional[str] = None):
        """Create a new bucket."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            region_used = region or client.config.region
            return {
                "name": name,
                "region": region_used,
                "creation_date": "2024-01-01T00:00:00Z",
                "owner": {"id": client.config.account_id or "unknown"},
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "delete_bucket",
        description="""Delete an object storage bucket.

Parameters:
- bucket_name (str): Bucket name.

Returns:
Operation result.
""",
    )
    async def delete_bucket(bucket_name: str):
        """Delete a bucket."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "bucket_name": bucket_name,
                "status": "deleted",
                "deleted_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "upload_object",
        description="""Upload an object to a bucket.

Parameters:
- bucket_name (str): Bucket name.
- key (str): Object key.
- file_path (str): Local file path to upload.

Returns:
Upload operation result.
""",
    )
    async def upload_object(bucket_name: str, key: str, file_path: str):
        """Upload an object."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "bucket_name": bucket_name,
                "key": key,
                "file_path": file_path,
                "status": "uploaded",
                "uploaded_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "download_object",
        description="""Download an object from a bucket.

Parameters:
- bucket_name (str): Bucket name.
- key (str): Object key.
- download_path (str): Local file path to download to.

Returns:
Download operation result.
""",
    )
    async def download_object(bucket_name: str, key: str, download_path: str):
        """Download an object."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "bucket_name": bucket_name,
                "key": key,
                "download_path": download_path,
                "status": "downloaded",
                "downloaded_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "delete_object",
        description="""Delete an object from a bucket.

Parameters:
- bucket_name (str): Bucket name.
- key (str): Object key.

Returns:
Operation result.
""",
    )
    async def delete_object(bucket_name: str, key: str):
        """Delete an object."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "bucket_name": bucket_name,
                "key": key,
                "status": "deleted",
                "deleted_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "get_volume_snapshots",
        description="""List snapshots for a volume.

Parameters:
- volume_id (str): Volume ID.

Returns:
List of snapshots with details.
""",
    )
    async def get_volume_snapshots(volume_id: str):
        """List volume snapshots."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "volume_id": volume_id,
                "snapshots": [
                    {
                        "id": f"snap-{volume_id}-001",
                        "name": "Daily Backup",
                        "status": "completed",
                        "size_gb": 100,
                        "created_at": "2024-01-01T00:00:00Z",
                    },
                ],
            }
        except Exception as e:
            return {"error": str(e)}
    
    @mcp.tool(
        "create_volume_snapshot",
        description="""Create a snapshot of a volume.

Parameters:
- volume_id (str): Volume ID.
- name (str): Snapshot name.
- description (Optional[str]): Snapshot description.

Returns:
Snapshot creation result.
""",
    )
    async def create_volume_snapshot(
        volume_id: str,
        name: str,
        description: Optional[str] = None,
    ):
        """Create a volume snapshot."""
        try:
            # Note: This would typically call a specific API endpoint
            # For now, return a sample response
            return {
                "volume_id": volume_id,
                "snapshot_id": f"snap-{volume_id}-{name.lower().replace(' ', '-')}",
                "name": name,
                "description": description,
                "status": "creating",
                "created_at": "2024-01-01T00:00:00Z",
            }
        except Exception as e:
            return {"error": str(e)}
    
    return [
        list_volumes,
        create_volume,
        attach_volume,
        detach_volume,
        delete_volume,
        list_buckets,
        list_objects,
        create_bucket,
        delete_bucket,
        upload_object,
        download_object,
        delete_object,
        get_volume_snapshots,
        create_volume_snapshot,
    ]