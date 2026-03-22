"""
Tests for Mobile Cloud client.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from src.mobile_cloud_mcp_server.config import Config
from src.mobile_cloud_mcp_server.client import MobileCloudClient


@pytest.fixture
def mock_config():
    """Create mock configuration."""
    return Config(
        access_key_id="test-access-key",
        secret_access_key="test-secret-key",
        region="test-region",
        endpoint="https://test.endpoint.com",
    )


@pytest.fixture
def mock_client(mock_config):
    """Create mock client."""
    with patch("httpx.AsyncClient") as mock_client_class:
        mock_http_client = AsyncMock()
        mock_client_class.return_value = mock_http_client
        
        client = MobileCloudClient(mock_config)
        client.client = mock_http_client
        
        yield client


@pytest.mark.asyncio
async def test_client_initialization(mock_config):
    """Test client initialization."""
    with patch("httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        client = MobileCloudClient(mock_config)
        
        assert client.config == mock_config
        assert client.client == mock_client
        assert client.base_headers["Content-Type"] == "application/json"
        assert client.base_headers["Accept"] == "application/json"


@pytest.mark.asyncio
async def test_sign_request(mock_config):
    """Test request signing."""
    with patch("httpx.AsyncClient"):
        client = MobileCloudClient(mock_config)
        
        # Test signing with minimal parameters
        headers = client._sign_request("GET", "/test")
        
        assert "X-MobileCloud-AccessKeyId" in headers
        assert "X-MobileCloud-Timestamp" in headers
        assert "X-MobileCloud-Signature" in headers
        assert headers["X-MobileCloud-AccessKeyId"] == "test-access-key"
        
        # Test signing with params and body
        headers = client._sign_request(
            "POST",
            "/test",
            params={"param1": "value1"},
            body={"key": "value"},
        )
        
        assert "X-MobileCloud-AccessKeyId" in headers
        assert "X-MobileCloud-Timestamp" in headers
        assert "X-MobileCloud-Signature" in headers


@pytest.mark.asyncio
async def test_list_instances(mock_client):
    """Test list_instances method."""
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "instances": [
            {"id": "instance-1", "name": "Test Instance 1"},
            {"id": "instance-2", "name": "Test Instance 2"},
        ]
    }
    mock_response.raise_for_status.return_value = None
    mock_client.client.get.return_value = mock_response
    
    instances = await mock_client.list_instances()
    
    assert len(instances) == 2
    assert instances[0]["id"] == "instance-1"
    assert instances[1]["name"] == "Test Instance 2"
    
    # Verify request was made with correct parameters
    mock_client.client.get.assert_called_once()
    call_args = mock_client.client.get.call_args
    assert call_args[0][0] == "https://test.endpoint.com/v1/instances"
    assert "region" in call_args[1]["params"]


@pytest.mark.asyncio
async def test_create_instance(mock_client):
    """Test create_instance method."""
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "id": "new-instance",
        "name": "New Instance",
        "status": "creating",
    }
    mock_response.raise_for_status.return_value = None
    mock_client.client.post.return_value = mock_response
    
    instance_data = {
        "name": "New Instance",
        "instance_type": "ecs.s1.small",
        "image_id": "image-123",
        "vpc_id": "vpc-123",
        "subnet_id": "subnet-123",
        "security_group_id": "sg-123",
        "key_pair_name": "my-key",
        "disk_size": 40,
        "disk_type": "SSD",
        "zone": "zone-1",
    }
    
    result = await mock_client.create_instance(**instance_data)
    
    assert result["id"] == "new-instance"
    assert result["name"] == "New Instance"
    assert result["status"] == "creating"
    
    # Verify request was made
    mock_client.client.post.assert_called_once()


@pytest.mark.asyncio
async def test_list_vpcs(mock_client):
    """Test list_vpcs method."""
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "vpcs": [
            {"id": "vpc-1", "name": "VPC 1"},
            {"id": "vpc-2", "name": "VPC 2"},
        ]
    }
    mock_response.raise_for_status.return_value = None
    mock_client.client.get.return_value = mock_response
    
    vpcs = await mock_client.list_vpcs()
    
    assert len(vpcs) == 2
    assert vpcs[0]["id"] == "vpc-1"
    assert vpcs[1]["name"] == "VPC 2"


@pytest.mark.asyncio
async def test_list_volumes(mock_client):
    """Test list_volumes method."""
    mock_response = AsyncMock()
    mock_response.json.return_value = {
        "volumes": [
            {"id": "vol-1", "name": "Volume 1", "size_gb": 100},
            {"id": "vol-2", "name": "Volume 2", "size_gb": 200},
        ]
    }
    mock_response.raise_for_status.return_value = None
    mock_client.client.get.return_value = mock_response
    
    volumes = await mock_client.list_volumes()
    
    assert len(volumes) == 2
    assert volumes[0]["id"] == "vol-1"
    assert volumes[1]["size_gb"] == 200


@pytest.mark.asyncio
async def test_error_handling(mock_client):
    """Test error handling in requests."""
    mock_response = AsyncMock()
    mock_response.raise_for_status.side_effect = Exception("HTTP Error")
    mock_response.status_code = 500
    mock_response.text = "Internal Server Error"
    mock_client.client.get.return_value = mock_response
    
    with pytest.raises(Exception, match="HTTP error"):
        await mock_client.list_instances()


@pytest.mark.asyncio
async def test_client_close(mock_client):
    """Test client close method."""
    await mock_client.close()
    mock_client.client.aclose.assert_called_once()


@pytest.mark.asyncio
async def test_client_context_manager(mock_config):
    """Test client context manager."""
    with patch("httpx.AsyncClient") as mock_client_class:
        mock_http_client = AsyncMock()
        mock_client_class.return_value = mock_http_client
        
        async with MobileCloudClient(mock_config) as client:
            assert isinstance(client, MobileCloudClient)
            assert client.client == mock_http_client
        
        # Verify client was closed
        mock_http_client.aclose.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])