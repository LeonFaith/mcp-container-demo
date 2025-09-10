#!/bin/bash
# Script to connect Claude Code to our containerized MCP server
# This script acts as a bridge between Claude Code and the Docker container

# Check if container is running
if ! docker ps | grep -q "mcp-network-tools-server"; then
    echo "Error: MCP container is not running" >&2
    echo "Start it with: docker-compose up -d" >&2
    exit 1
fi

# Forward stdin/stdout to the container
exec docker exec -i mcp-network-tools-server python3 /app/mcp-server.py