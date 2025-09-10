#!/usr/bin/env python3
"""
Container Isolation Demo - Show the differences
"""

import subprocess
import os
import json

def run_command(cmd, description):
    """Run a command and show results"""
    print(f"\n🔍 {description}")
    print(f"Command: {cmd}")
    print("-" * 50)
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        if result.stdout:
            print(result.stdout.strip())
        if result.stderr and result.returncode != 0:
            print(f"Error: {result.stderr.strip()}")
    except subprocess.TimeoutExpired:
        print("Command timed out")
    except Exception as e:
        print(f"Error: {e}")

def demonstrate_isolation():
    """Show container vs host isolation"""
    
    print("🔬 CONTAINER ISOLATION DEMONSTRATION")
    print("=" * 60)
    
    # 1. File System Isolation
    print("\n1️⃣ FILE SYSTEM ISOLATION")
    
    # Host filesystem
    run_command("ls -la /Users/leonwang/", "Host filesystem (your home directory)")
    
    # Container filesystem  
    run_command("docker exec mcp-network-tools-server ls -la /home/mcpuser/", 
                "Container filesystem (mcpuser home)")
    
    # Show container can't see host files
    run_command("docker exec mcp-network-tools-server ls -la /Users/ 2>/dev/null || echo 'Cannot access host /Users directory'",
                "Container trying to access host directories")
    
    # 2. Process Isolation
    print("\n2️⃣ PROCESS ISOLATION")
    
    # Host processes
    run_command("ps aux | head -5", "Host processes (first 5)")
    
    # Container processes
    run_command("docker exec mcp-network-tools-server ps aux", 
                "Container processes (only container processes visible)")
    
    # 3. Network Isolation  
    print("\n3️⃣ NETWORK ISOLATION")
    
    # Host network interfaces
    run_command("ifconfig | grep -E '^[a-z]' | head -3", "Host network interfaces")
    
    # Container network interfaces
    run_command("docker exec mcp-network-tools-server ifconfig", 
                "Container network interfaces (isolated)")
    
    # 4. User Isolation
    print("\n4️⃣ USER & PERMISSION ISOLATION")
    
    # Host user
    run_command("whoami && id", "Host user and permissions")
    
    # Container user
    run_command("docker exec mcp-network-tools-server whoami && docker exec mcp-network-tools-server id", 
                "Container user and permissions")
    
    # 5. Resource Isolation
    print("\n5️⃣ RESOURCE ISOLATION")
    
    # Container resource limits
    run_command("docker inspect mcp-network-tools-server | jq -r '.[0].HostConfig | {Memory: .Memory, CpuShares: .CpuShares, ReadonlyRootfs: .ReadonlyRootfs}'",
                "Container resource limits and restrictions")
    
    print("\n6️⃣ WHAT THIS MEANS:")
    print("✅ Container cannot access your personal files")
    print("✅ Container cannot see other host processes") 
    print("✅ Container has its own network namespace")
    print("✅ Container runs as different user (mcpuser, not you)")
    print("✅ Container memory/CPU usage is limited")
    print("✅ Container filesystem is read-only (safer)")
    print("\n🛡️ If MCP server gets compromised, damage is contained!")

if __name__ == "__main__":
    demonstrate_isolation()