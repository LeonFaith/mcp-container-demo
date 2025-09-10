#!/usr/bin/env python3
"""
Simple MCP Server Example - Network Tools
Provides basic network diagnostic tools via MCP protocol
"""

import json
import subprocess
import sys
from typing import Any, Dict, List

class MCPServer:
    def __init__(self):
        self.tools = {
            "ping": {
                "name": "ping",
                "description": "Ping a host to check connectivity",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Host to ping"}
                    },
                    "required": ["host"]
                }
            },
            "dns_lookup": {
                "name": "dns_lookup", 
                "description": "Perform DNS lookup for a hostname",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "hostname": {"type": "string", "description": "Hostname to lookup"}
                    },
                    "required": ["hostname"]
                }
            }
        }

    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP requests"""
        method = request.get("method")
        
        if method == "tools/list":
            return {
                "tools": list(self.tools.values())
            }
        elif method == "tools/call":
            return self.call_tool(request.get("params", {}))
        else:
            return {"error": f"Unknown method: {method}"}

    def call_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tool calls"""
        name = params.get("name")
        arguments = params.get("arguments", {})
        
        try:
            if name == "ping":
                return self.ping_host(arguments.get("host"))
            elif name == "dns_lookup":
                return self.dns_lookup(arguments.get("hostname"))
            else:
                return {"error": f"Unknown tool: {name}"}
        except Exception as e:
            return {"error": str(e)}

    def ping_host(self, host: str) -> Dict[str, Any]:
        """Ping a host"""
        try:
            result = subprocess.run(
                ["ping", "-c", "3", host], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            return {
                "content": [
                    {
                        "type": "text",
                        "text": f"Ping results for {host}:\n{result.stdout}"
                    }
                ]
            }
        except subprocess.TimeoutExpired:
            return {"error": f"Ping to {host} timed out"}
        except Exception as e:
            return {"error": f"Ping failed: {str(e)}"}

    def dns_lookup(self, hostname: str) -> Dict[str, Any]:
        """Perform DNS lookup"""
        try:
            result = subprocess.run(
                ["nslookup", hostname], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            return {
                "content": [
                    {
                        "type": "text", 
                        "text": f"DNS lookup for {hostname}:\n{result.stdout}"
                    }
                ]
            }
        except Exception as e:
            return {"error": f"DNS lookup failed: {str(e)}"}

    def run(self):
        """Main server loop - simplified for demo"""
        print("MCP Network Tools Server started", file=sys.stderr)
        
        # Check if we're running with --health flag for health checks
        if len(sys.argv) > 1 and sys.argv[1] == '--health':
            print("Server is healthy", file=sys.stderr)
            return
        
        # In a real MCP server, this would handle the MCP protocol
        # For demo purposes, we'll keep it running and handle JSON-RPC over stdin/stdout
        try:
            while True:
                try:
                    line = sys.stdin.readline()
                    if not line:
                        # EOF reached, keep running but sleep
                        import time
                        time.sleep(1)
                        continue
                        
                    line = line.strip()
                    if not line:
                        continue
                        
                    request = json.loads(line)
                    response = self.handle_request(request)
                    print(json.dumps(response))
                    sys.stdout.flush()
                except json.JSONDecodeError:
                    print(json.dumps({"error": "Invalid JSON"}))
                    sys.stdout.flush()
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(json.dumps({"error": f"Server error: {str(e)}"}))
                    sys.stdout.flush()
        except Exception as e:
            print(f"Fatal server error: {e}", file=sys.stderr)

if __name__ == "__main__":
    server = MCPServer()
    server.run()