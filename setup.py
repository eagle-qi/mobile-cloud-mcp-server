"""
Setup script for Mobile Cloud MCP Server.

This file is kept for compatibility.
Use pyproject.toml for modern packaging.
"""

from setuptools import setup, find_packages

# Read requirements
with open("requirements.txt", "r") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

# Read README
with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="mobile-cloud-mcp-server",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Mobile Cloud Management MCP Server for China Mobile Cloud",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/mobile-cloud-mcp-server",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: System :: Systems Administration",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "isort>=5.12.0",
            "mypy>=1.0.0",
            "ruff>=0.0.280",
        ],
    },
    entry_points={
        "console_scripts": [
            "mobile-cloud-mcp-server=mobile_cloud_mcp_server.__main__:main",
        ],
    },
)