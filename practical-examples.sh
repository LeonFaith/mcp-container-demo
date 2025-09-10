#!/bin/bash
# Practical Docker + MCP Examples for Network Engineers

set -e

echo "🚀 Network Engineer's Docker + MCP Mastery Lab"
echo "=============================================="

# Function to run example with explanation
run_example() {
    echo -e "\n📋 $1"
    echo "Command: $2"
    echo "---"
    eval "$2"
    echo -e "\n✅ Example completed!\n"
}

# Example 1: Basic Network Discovery
run_example "Network Discovery with Docker" \
    "docker run --rm nicolaka/netshoot nmap -sn 172.17.0.0/16"

# Example 2: DNS Analysis
run_example "DNS Analysis" \
    "docker run --rm nicolaka/netshoot dig @8.8.8.8 google.com +trace"

# Example 3: Network Performance Test
run_example "Network Performance Testing" \
    "docker run --rm -d --name iperf-server networkstatic/iperf3 -s && \
     sleep 2 && \
     docker run --rm --link iperf-server networkstatic/iperf3 -c iperf-server -t 5 && \
     docker stop iperf-server"

# Example 4: Test Advanced MCP Server
echo "📋 Testing Advanced MCP Network Server"
echo "Building advanced container..."

# Build the advanced container
docker build -f Dockerfile.advanced -t advanced-network-mcp .

# Start it
docker run -d --name test-advanced-mcp --cap-add=NET_RAW advanced-network-mcp

echo "Waiting for server to start..."
sleep 3

# Test network scan
echo "Testing network scanning capability..."
echo '{"method": "tools/call", "params": {"name": "network_scan", "arguments": {"network": "127.0.0.0/30"}}}' | \
    docker exec -i test-advanced-mcp python3 /app/mcp-server.py | head -1

# Test port scan
echo "Testing port scanning..."
echo '{"method": "tools/call", "params": {"name": "port_scan", "arguments": {"host": "google.com", "ports": "80,443"}}}' | \
    docker exec -i test-advanced-mcp python3 /app/mcp-server.py | head -1

# Clean up
docker stop test-advanced-mcp
docker rm test-advanced-mcp

echo -e "\n🎉 All examples completed successfully!"
echo "Next steps:"
echo "1. Start the full monitoring stack: docker-compose -f docker-compose.advanced.yml up -d"
echo "2. Access Grafana at http://localhost:3000 (admin/netops123)"
echo "3. Access Prometheus at http://localhost:9090"
echo "4. Use the netops-toolbox container for network testing"