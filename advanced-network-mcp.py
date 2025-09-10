#!/usr/bin/env python3
"""
Advanced Network MCP Server - Production Ready
Demonstrates enterprise-grade network automation via MCP
"""

import json
import subprocess
import sys
import ipaddress
import socket
import concurrent.futures
from typing import Any, Dict, List, Optional
import logging
import time

class NetworkMCPServer:
    def __init__(self):
        self.setup_logging()
        self.tools = {
            "network_scan": {
                "name": "network_scan",
                "description": "Scan network range for active hosts",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "network": {"type": "string", "description": "Network CIDR (e.g. 192.168.1.0/24)"},
                        "timeout": {"type": "number", "description": "Timeout in seconds", "default": 1}
                    },
                    "required": ["network"]
                }
            },
            "port_scan": {
                "name": "port_scan", 
                "description": "Scan common ports on target host",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Target host IP/hostname"},
                        "ports": {"type": "string", "description": "Port range (e.g. '22,80,443' or '1-1000')", "default": "22,23,53,80,443,993,995"}
                    },
                    "required": ["host"]
                }
            },
            "traceroute": {
                "name": "traceroute",
                "description": "Trace network path to destination", 
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "destination": {"type": "string", "description": "Target hostname or IP"},
                        "max_hops": {"type": "number", "description": "Maximum hops", "default": 30}
                    },
                    "required": ["destination"]
                }
            },
            "bandwidth_test": {
                "name": "bandwidth_test",
                "description": "Test network bandwidth using iperf3",
                "inputSchema": {
                    "type": "object", 
                    "properties": {
                        "server": {"type": "string", "description": "iperf3 server address"},
                        "duration": {"type": "number", "description": "Test duration in seconds", "default": 10},
                        "parallel": {"type": "number", "description": "Parallel streams", "default": 1}
                    },
                    "required": ["server"]
                }
            },
            "snmp_walk": {
                "name": "snmp_walk",
                "description": "Perform SNMP walk on device",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "SNMP target host"},
                        "community": {"type": "string", "description": "SNMP community string", "default": "public"},
                        "oid": {"type": "string", "description": "Starting OID", "default": "1.3.6.1.2.1.1"}
                    },
                    "required": ["host"]
                }
            },
            "network_interfaces": {
                "name": "network_interfaces",
                "description": "Get network interface information",
                "inputSchema": {"type": "object", "properties": {}}
            }
        }

    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[logging.StreamHandler(sys.stderr)]
        )
        self.logger = logging.getLogger('NetworkMCP')

    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP requests with proper error handling"""
        method = request.get("method")
        self.logger.info(f"Handling request: {method}")
        
        try:
            if method == "tools/list":
                return {"tools": list(self.tools.values())}
            elif method == "tools/call":
                return self.call_tool(request.get("params", {}))
            else:
                return {"error": f"Unknown method: {method}"}
        except Exception as e:
            self.logger.error(f"Request handling error: {e}")
            return {"error": f"Server error: {str(e)}"}

    def call_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute network tools with validation"""
        name = params.get("name")
        arguments = params.get("arguments", {})
        
        self.logger.info(f"Executing tool: {name} with args: {arguments}")
        
        try:
            # Route to appropriate tool handler
            if name == "network_scan":
                return self.network_scan(arguments.get("network"), arguments.get("timeout", 1))
            elif name == "port_scan":
                return self.port_scan(arguments.get("host"), arguments.get("ports", "22,80,443"))
            elif name == "traceroute":
                return self.traceroute(arguments.get("destination"), arguments.get("max_hops", 30))
            elif name == "bandwidth_test":
                return self.bandwidth_test(
                    arguments.get("server"), 
                    arguments.get("duration", 10),
                    arguments.get("parallel", 1)
                )
            elif name == "snmp_walk":
                return self.snmp_walk(
                    arguments.get("host"),
                    arguments.get("community", "public"),
                    arguments.get("oid", "1.3.6.1.2.1.1")
                )
            elif name == "network_interfaces":
                return self.network_interfaces()
            else:
                return {"error": f"Unknown tool: {name}"}
        except Exception as e:
            self.logger.error(f"Tool execution error: {e}")
            return {"error": str(e)}

    def network_scan(self, network: str, timeout: float = 1) -> Dict[str, Any]:
        """Scan network range for active hosts"""
        try:
            net = ipaddress.IPv4Network(network, strict=False)
            active_hosts = []
            
            def ping_host(ip):
                try:
                    result = subprocess.run(
                        ['ping', '-c', '1', '-W', str(int(timeout * 1000)), str(ip)],
                        capture_output=True,
                        timeout=timeout + 1
                    )
                    if result.returncode == 0:
                        # Try to get hostname
                        try:
                            hostname = socket.gethostbyaddr(str(ip))[0]
                        except:
                            hostname = str(ip)
                        return {"ip": str(ip), "hostname": hostname, "status": "up"}
                except:
                    pass
                return None
            
            # Use thread pool for concurrent scanning
            with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
                futures = {executor.submit(ping_host, ip): ip for ip in net.hosts()}
                for future in concurrent.futures.as_completed(futures):
                    result = future.result()
                    if result:
                        active_hosts.append(result)
            
            scan_summary = f"Network Scan Results for {network}:\n"
            scan_summary += f"Total hosts scanned: {net.num_addresses - 2}\n"
            scan_summary += f"Active hosts found: {len(active_hosts)}\n\n"
            
            for host in sorted(active_hosts, key=lambda x: ipaddress.IPv4Address(x['ip'])):
                scan_summary += f"✅ {host['ip']} ({host['hostname']}) - UP\n"
            
            return {
                "content": [{"type": "text", "text": scan_summary}],
                "metadata": {"active_count": len(active_hosts), "scanned_network": network}
            }
            
        except Exception as e:
            return {"error": f"Network scan failed: {str(e)}"}

    def port_scan(self, host: str, ports: str) -> Dict[str, Any]:
        """Scan ports on target host"""
        try:
            # Parse port specification
            port_list = []
            for port_spec in ports.split(','):
                if '-' in port_spec:
                    start, end = map(int, port_spec.split('-'))
                    port_list.extend(range(start, end + 1))
                else:
                    port_list.append(int(port_spec))
            
            def scan_port(port):
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(2)
                    result = sock.connect_ex((host, port))
                    sock.close()
                    
                    if result == 0:
                        try:
                            service = socket.getservbyport(port)
                        except:
                            service = "unknown"
                        return {"port": port, "status": "open", "service": service}
                except:
                    pass
                return None
            
            open_ports = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
                futures = {executor.submit(scan_port, port): port for port in port_list}
                for future in concurrent.futures.as_completed(futures):
                    result = future.result()
                    if result:
                        open_ports.append(result)
            
            scan_result = f"Port Scan Results for {host}:\n"
            scan_result += f"Scanned {len(port_list)} ports\n"
            scan_result += f"Open ports: {len(open_ports)}\n\n"
            
            for port_info in sorted(open_ports, key=lambda x: x['port']):
                scan_result += f"✅ Port {port_info['port']}/tcp - {port_info['service'].upper()}\n"
            
            return {
                "content": [{"type": "text", "text": scan_result}],
                "metadata": {"open_ports": len(open_ports), "target": host}
            }
            
        except Exception as e:
            return {"error": f"Port scan failed: {str(e)}"}

    def traceroute(self, destination: str, max_hops: int = 30) -> Dict[str, Any]:
        """Perform traceroute to destination"""
        try:
            result = subprocess.run(
                ['traceroute', '-m', str(max_hops), destination],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                "content": [{"type": "text", "text": f"Traceroute to {destination}:\n{result.stdout}"}]
            }
        except subprocess.TimeoutExpired:
            return {"error": f"Traceroute to {destination} timed out"}
        except Exception as e:
            return {"error": f"Traceroute failed: {str(e)}"}

    def bandwidth_test(self, server: str, duration: int = 10, parallel: int = 1) -> Dict[str, Any]:
        """Test bandwidth using iperf3"""
        try:
            cmd = ['iperf3', '-c', server, '-t', str(duration), '-P', str(parallel), '-J']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=duration + 30)
            
            if result.returncode == 0:
                # Parse JSON output for structured results
                try:
                    data = json.loads(result.stdout)
                    summary = data.get('end', {}).get('sum_received', {})
                    bandwidth_mbps = summary.get('bits_per_second', 0) / 1_000_000
                    
                    test_result = f"Bandwidth Test Results:\n"
                    test_result += f"Server: {server}\n"
                    test_result += f"Duration: {duration}s\n"
                    test_result += f"Parallel streams: {parallel}\n"
                    test_result += f"Bandwidth: {bandwidth_mbps:.2f} Mbps\n"
                    test_result += f"Bytes transferred: {summary.get('bytes', 0):,}\n"
                    
                    return {"content": [{"type": "text", "text": test_result}]}
                except:
                    return {"content": [{"type": "text", "text": f"Bandwidth test output:\n{result.stdout}"}]}
            else:
                return {"error": f"iperf3 test failed: {result.stderr}"}
                
        except Exception as e:
            return {"error": f"Bandwidth test failed: {str(e)}"}

    def snmp_walk(self, host: str, community: str = "public", oid: str = "1.3.6.1.2.1.1") -> Dict[str, Any]:
        """Perform SNMP walk"""
        try:
            result = subprocess.run(
                ['snmpwalk', '-v2c', '-c', community, host, oid],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "content": [{"type": "text", "text": f"SNMP Walk for {host} (Community: {community}, OID: {oid}):\n{result.stdout}"}]
            }
        except Exception as e:
            return {"error": f"SNMP walk failed: {str(e)}"}

    def network_interfaces(self) -> Dict[str, Any]:
        """Get network interface information"""
        try:
            result = subprocess.run(['ip', 'addr', 'show'], capture_output=True, text=True)
            return {
                "content": [{"type": "text", "text": f"Network Interfaces:\n{result.stdout}"}]
            }
        except Exception as e:
            return {"error": f"Interface query failed: {str(e)}"}

    def run(self):
        """Main server loop with health checks"""
        self.logger.info("Advanced Network MCP Server started")
        
        if len(sys.argv) > 1 and sys.argv[1] == '--health':
            self.logger.info("Health check requested")
            print("Healthy", file=sys.stderr)
            return
        
        try:
            while True:
                try:
                    line = sys.stdin.readline()
                    if not line:
                        time.sleep(0.1)
                        continue
                        
                    line = line.strip()
                    if not line:
                        continue
                    
                    request = json.loads(line)
                    response = self.handle_request(request)
                    print(json.dumps(response))
                    sys.stdout.flush()
                    
                except json.JSONDecodeError as e:
                    self.logger.error(f"JSON decode error: {e}")
                    print(json.dumps({"error": "Invalid JSON"}))
                    sys.stdout.flush()
                except KeyboardInterrupt:
                    self.logger.info("Shutting down gracefully")
                    break
                except Exception as e:
                    self.logger.error(f"Unexpected error: {e}")
                    print(json.dumps({"error": f"Server error: {str(e)}"}))
                    sys.stdout.flush()
                    
        except Exception as e:
            self.logger.error(f"Fatal server error: {e}")

if __name__ == "__main__":
    server = NetworkMCPServer()
    server.run()