#!/bin/bash
# Start MCP Inspector for testing the FastMCP server
# Run this from the `implementation/` directory

mkdir -p .npm-cache
NPM_CONFIG_CACHE="$PWD/.npm-cache" npx -y @modelcontextprotocol/inspector python mcp_server.py
