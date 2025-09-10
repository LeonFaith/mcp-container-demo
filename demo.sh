#!/bin/bash
# Demo script for containerized MCP server

echo "🚀 MCP Server Container Demo"
echo "================================"
echo

# Check container status
echo "📊 Container Status:"
docker-compose ps
echo

# Test 1: List available tools
echo "🔧 Available Tools:"
echo '{"method": "tools/list"}' | docker exec -i mcp-network-tools-server python3 /app/mcp-server.py 2>/dev/null | jq '.'
echo

# Test 2: Ping test
echo "🏓 Ping Test (8.8.8.8):"
echo '{"method": "tools/call", "params": {"name": "ping", "arguments": {"host": "8.8.8.8"}}}' | docker exec -i mcp-network-tools-server python3 /app/mcp-server.py 2>/dev/null | jq -r '.content[0].text'
echo

# Test 3: DNS Lookup
echo "🔍 DNS Lookup (google.com):"  
echo '{"method": "tools/call", "params": {"name": "dns_lookup", "arguments": {"hostname": "google.com"}}}' | docker exec -i mcp-network-tools-server python3 /app/mcp-server.py 2>/dev/null | jq -r '.content[0].text'
echo

# Show resource usage
echo "💾 Resource Usage:"
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}" mcp-network-tools-server
echo

# Show container security
echo "🔒 Security Features:"
echo "- Running as non-root user (mcpuser)"
echo "- Read-only filesystem with tmpfs for /tmp"
echo "- Memory limit: 128MB"
echo "- CPU limit: 0.5 cores"
echo "- Isolated network"
echo "- No new privileges allowed"

echo
echo "✅ Demo completed! MCP server is running securely in a container."