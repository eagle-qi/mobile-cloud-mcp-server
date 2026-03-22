"""
Tests for configuration management.
"""

import os
import pytest
from src.mobile_cloud_mcp_server.config import Config


def test_config_from_env():
    """Test creating config from environment variables."""
    # Set environment variables
    os.environ["MOBILE_CLOUD_ACCESS_KEY_ID"] = "test-access-key"
    os.environ["MOBILE_CLOUD_SECRET_ACCESS_KEY"] = "test-secret-key"
    os.environ["MOBILE_CLOUD_REGION"] = "test-region"
    os.environ["MOBILE_CLOUD_ENDPOINT"] = "https://test.endpoint.com"
    
    config = Config.from_env()
    
    assert config.access_key_id == "test-access-key"
    assert config.secret_access_key == "test-secret-key"
    assert config.region == "test-region"
    assert config.endpoint == "https://test.endpoint.com"
    
    # Clean up
    del os.environ["MOBILE_CLOUD_ACCESS_KEY_ID"]
    del os.environ["MOBILE_CLOUD_SECRET_ACCESS_KEY"]
    del os.environ["MOBILE_CLOUD_REGION"]
    del os.environ["MOBILE_CLOUD_ENDPOINT"]


def test_config_validation():
    """Test config validation."""
    # Valid config
    config = Config(
        access_key_id="test-access-key",
        secret_access_key="test-secret-key",
        region="test-region",
        endpoint="https://test.endpoint.com",
    )
    
    # Should not raise exception
    config.validate()
    
    # Test missing required fields
    with pytest.raises(ValueError, match="Access key ID and secret access key are required"):
        Config(access_key_id="", secret_access_key="test").validate()
    
    with pytest.raises(ValueError, match="Access key ID and secret access key are required"):
        Config(access_key_id="test", secret_access_key="").validate()
    
    # Test invalid endpoint
    with pytest.raises(ValueError, match="Invalid endpoint"):
        Config(
            access_key_id="test",
            secret_access_key="test",
            region="test",
            endpoint="invalid-endpoint",
        ).validate()
    
    # Test invalid timeout
    with pytest.raises(ValueError, match="Invalid timeout"):
        Config(
            access_key_id="test",
            secret_access_key="test",
            region="test",
            endpoint="https://test.com",
            timeout=0,
        ).validate()
    
    # Test invalid log level
    with pytest.raises(ValueError, match="Invalid log level"):
        Config(
            access_key_id="test",
            secret_access_key="test",
            region="test",
            endpoint="https://test.com",
            log_level="INVALID",
        ).validate()


def test_config_defaults():
    """Test config default values."""
    config = Config(
        access_key_id="test-access-key",
        secret_access_key="test-secret-key",
    )
    
    assert config.region == "cn-north-1"
    assert config.endpoint == "https://ecs.10086.cn"
    assert config.timeout == 30
    assert config.max_retries == 3
    assert config.retry_delay == 1.0
    assert config.log_level == "INFO"


def test_config_optional_fields():
    """Test config optional fields."""
    config = Config(
        access_key_id="test-access-key",
        secret_access_key="test-secret-key",
        project_id="test-project",
        account_id="test-account",
    )
    
    assert config.project_id == "test-project"
    assert config.account_id == "test-account"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])