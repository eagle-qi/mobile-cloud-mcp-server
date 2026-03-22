"""
Mobile Cloud MCP Server

A Model Context Protocol (MCP) server for managing China Mobile Cloud resources.
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .config import Config
from .client import MobileCloudClient
from .server import MobileCloudMCPServer

__all__ = [
    "Config",
    "MobileCloudClient",
    "MobileCloudMCPServer",
]