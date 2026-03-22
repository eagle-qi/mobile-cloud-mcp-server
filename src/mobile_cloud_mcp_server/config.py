"""
Configuration management for Mobile Cloud MCP Server.
"""

import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class Config:
    """Mobile Cloud configuration."""
    
    # Required API credentials
    access_key_id: str
    secret_access_key: str
    
    # Region and endpoint
    region: str = "cn-north-1"
    endpoint: str = "https://ecs.10086.cn"
    
    # Optional settings
    project_id: Optional[str] = None
    account_id: Optional[str] = None
    
    # Connection settings
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    
    # Logging
    log_level: str = "INFO"
    
    @classmethod
    def from_env(cls) -> "Config":
        """Create configuration from environment variables."""
        access_key_id = os.getenv("MOBILE_CLOUD_ACCESS_KEY_ID")
        secret_access_key = os.getenv("MOBILE_CLOUD_SECRET_ACCESS_KEY")
        
        if not access_key_id or not secret_access_key:
            raise ValueError(
                "MOBILE_CLOUD_ACCESS_KEY_ID and MOBILE_CLOUD_SECRET_ACCESS_KEY "
                "must be set in environment variables or .env file"
            )
        
        return cls(
            access_key_id=access_key_id,
            secret_access_key=secret_access_key,
            region=os.getenv("MOBILE_CLOUD_REGION", "cn-north-1"),
            endpoint=os.getenv("MOBILE_CLOUD_ENDPOINT", "https://ecs.10086.cn"),
            project_id=os.getenv("MOBILE_CLOUD_PROJECT_ID"),
            account_id=os.getenv("MOBILE_CLOUD_ACCOUNT_ID"),
            timeout=int(os.getenv("REQUESTS_TIMEOUT", "30")),
            max_retries=int(os.getenv("MAX_RETRIES", "3")),
            retry_delay=float(os.getenv("RETRY_DELAY", "1.0")),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        )
    
    def validate(self) -> None:
        """Validate configuration values."""
        if not self.access_key_id or not self.secret_access_key:
            raise ValueError("Access key ID and secret access key are required")
        
        if not self.region:
            raise ValueError("Region is required")
        
        if not self.endpoint:
            raise ValueError("Endpoint is required")
        
        if not self.endpoint.startswith(("http://", "https://")):
            raise ValueError(f"Invalid endpoint: {self.endpoint}. Must start with http:// or https://")
        
        if self.timeout <= 0:
            raise ValueError(f"Invalid timeout: {self.timeout}. Must be positive")
        
        if self.max_retries < 0:
            raise ValueError(f"Invalid max_retries: {self.max_retries}. Must be non-negative")
        
        if self.retry_delay < 0:
            raise ValueError(f"Invalid retry_delay: {self.retry_delay}. Must be non-negative")
        
        valid_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self.log_level not in valid_log_levels:
            raise ValueError(f"Invalid log level: {self.log_level}. Must be one of {valid_log_levels}")