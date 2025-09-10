#!/bin/bash
# Test script for MCP server container

set -e

CONTAINER_NAME="mcp-network-tools-server"

echo "Testing MCP Server Container..."

# Check if container is running
if ! docker ps | grep -q $CONTAINER_NAME; then
    echo "❌ Container $CONTAINER_NAME is not running"
    echo "Start it with: docker-compose up -d"
    exit 1
fi

echo "✅ Container is running"

# Test tools list
echo "Testing tools/list..."
TOOLS_RESPONSE=$(echo '{"method": "tools/list"}' | docker exec -i $CONTAINER_NAME python3 /app/mcp-server.py 2>/dev/null | head -1)
if echo "$TOOLS_RESPONSE" | grep -q "ping"; then
    echo "✅ Tools list working"
else
    echo "❌ Tools list failed"
    exit 1
fi

# Test ping tool
echo "Testing ping tool..."
PING_RESPONSE=$(echo '{"method": "tools/call", "params": {"name": "ping", "arguments": {"host": "8.8.8.8"}}}' | timeout 15 docker exec -i $CONTAINER_NAME python3 /app/mcp-server.py 2>/dev/null | head -1)
if echo "$PING_RESPONSE" | grep -q "content"; then
    echo "✅ Ping tool working"
else
    echo "❌ Ping tool failed"
fi

# Test DNS lookup
echo "Testing DNS lookup tool..."
DNS_RESPONSE=$(echo '{"method": "tools/call", "params": {"name": "dns_lookup", "arguments": {"hostname": "google.com"}}}' | timeout 15 docker exec -i $CONTAINER_NAME python3 /app/mcp-server.py 2>/dev/null | head -1)
if echo "$DNS_RESPONSE" | grep -q "content"; then
    echo "✅ DNS lookup tool working"
else
    echo "❌ DNS lookup tool failed"
fi

# Check container health
echo "Checking container health..."
HEALTH_STATUS=$(docker inspect --format='{{.State.Health.Status}}' $CONTAINER_NAME 2>/dev/null || echo "no health check")
echo "Health status: $HEALTH_STATUS"

# Show resource usage
echo "Container resource usage:"
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" $CONTAINER_NAME

echo "✅ MCP server container tests completed!"