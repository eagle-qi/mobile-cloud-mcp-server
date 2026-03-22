"""
Main entry point for Mobile Cloud MCP Server.
"""

import asyncio
import sys

from .server import main as server_main


def main():
    """Main entry point."""
    try:
        return asyncio.run(server_main())
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        return 0


if __name__ == "__main__":
    sys.exit(main())