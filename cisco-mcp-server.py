#!/usr/bin/env python3
"""
Cisco Network MCP Server - Enterprise Network Automation
Demonstrates real-world network device management via MCP
"""

import json
import sys
import logging
from typing import Dict, Any, List
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException
import concurrent.futures

class CiscoMCPServer:
    def __init__(self):
        self.setup_logging()
        self.tools = {
            "show_version": {
                "name": "show_version",
                "description": "Get device version information",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Device IP address"},
                        "username": {"type": "string", "description": "SSH username"},
                        "password": {"type": "string", "description": "SSH password"},
                        "device_type": {"type": "string", "description": "Device type", "default": "cisco_ios"}
                    },
                    "required": ["host", "username", "password"]
                }
            },
            "show_interfaces": {
                "name": "show_interfaces",
                "description": "Get interface status and statistics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Device IP address"},
                        "username": {"type": "string", "description": "SSH username"},
                        "password": {"type": "string", "description": "SSH password"},
                        "device_type": {"type": "string", "description": "Device type", "default": "cisco_ios"},
                        "interface": {"type": "string", "description": "Specific interface (optional)"}
                    },
                    "required": ["host", "username", "password"]
                }
            },
            "show_inventory": {
                "name": "show_inventory",
                "description": "Get device hardware inventory",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Device IP address"},
                        "username": {"type": "string", "description": "SSH username"},
                        "password": {"type": "string", "description": "SSH password"},
                        "device_type": {"type": "string", "description": "Device type", "default": "cisco_ios"}
                    },
                    "required": ["host", "username", "password"]
                }
            },
            "configure_interface": {
                "name": "configure_interface",
                "description": "Configure interface settings",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Device IP address"},
                        "username": {"type": "string", "description": "SSH username"},
                        "password": {"type": "string", "description": "SSH password"},
                        "device_type": {"type": "string", "description": "Device type", "default": "cisco_ios"},
                        "interface": {"type": "string", "description": "Interface name (e.g., GigabitEthernet0/1)"},
                        "ip_address": {"type": "string", "description": "IP address with subnet mask"},
                        "description": {"type": "string", "description": "Interface description"}
                    },
                    "required": ["host", "username", "password", "interface"]
                }
            },
            "backup_config": {
                "name": "backup_config",
                "description": "Backup device running configuration",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Device IP address"},
                        "username": {"type": "string", "description": "SSH username"},
                        "password": {"type": "string", "description": "SSH password"},
                        "device_type": {"type": "string", "description": "Device type", "default": "cisco_ios"}
                    },
                    "required": ["host", "username", "password"]
                }
            },
            "bulk_health_check": {
                "name": "bulk_health_check",
                "description": "Perform health checks on multiple devices",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "devices": {
                            "type": "array",
                            "description": "List of devices to check",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "host": {"type": "string"},
                                    "username": {"type": "string"},
                                    "password": {"type": "string"},
                                    "device_type": {"type": "string", "default": "cisco_ios"}
                                },
                                "required": ["host", "username", "password"]
                            }
                        }
                    },
                    "required": ["devices"]
                }
            }
        }

    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.StreamHandler(sys.stderr)]
        )
        self.logger = logging.getLogger('CiscoMCP')

    def create_connection(self, device_params: Dict[str, str]):
        """Create SSH connection to device"""
        try:
            connection = ConnectHandler(**device_params)
            return connection
        except NetmikoAuthenticationException:
            raise Exception("Authentication failed")
        except NetmikoTimeoutException:
            raise Exception("Connection timeout")
        except Exception as e:
            raise Exception(f"Connection failed: {str(e)}")

    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        method = request.get("method")
        
        if method == "tools/list":
            return {"tools": list(self.tools.values())}
        elif method == "tools/call":
            return self.call_tool(request.get("params", {}))
        else:
            return {"error": f"Unknown method: {method}"}

    def call_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name = params.get("name")
        arguments = params.get("arguments", {})
        
        try:
            if name == "show_version":
                return self.show_version(arguments)
            elif name == "show_interfaces":
                return self.show_interfaces(arguments)
            elif name == "show_inventory":
                return self.show_inventory(arguments)
            elif name == "configure_interface":
                return self.configure_interface(arguments)
            elif name == "backup_config":
                return self.backup_config(arguments)
            elif name == "bulk_health_check":
                return self.bulk_health_check(arguments)
            else:
                return {"error": f"Unknown tool: {name}"}
        except Exception as e:
            return {"error": str(e)}

    def show_version(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Get device version information"""
        device_params = {
            'device_type': args.get('device_type', 'cisco_ios'),
            'host': args['host'],
            'username': args['username'],
            'password': args['password'],
            'timeout': 30
        }
        
        try:
            with self.create_connection(device_params) as connection:
                output = connection.send_command("show version")
                
                # Extract key information
                lines = output.split('\n')
                version_info = {
                    'hostname': self._extract_hostname(output),
                    'ios_version': self._extract_ios_version(output),
                    'uptime': self._extract_uptime(output),
                    'model': self._extract_model(output)
                }
                
                result_text = f"Device Version Information for {args['host']}:\n"
                result_text += f"Hostname: {version_info['hostname']}\n"
                result_text += f"IOS Version: {version_info['ios_version']}\n"
                result_text += f"Model: {version_info['model']}\n"
                result_text += f"Uptime: {version_info['uptime']}\n\n"
                result_text += "Full Output:\n" + output
                
                return {
                    "content": [{"type": "text", "text": result_text}],
                    "metadata": version_info
                }
        except Exception as e:
            return {"error": f"Failed to get version info: {str(e)}"}

    def show_interfaces(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Get interface status and statistics"""
        device_params = {
            'device_type': args.get('device_type', 'cisco_ios'),
            'host': args['host'],
            'username': args['username'],
            'password': args['password'],
            'timeout': 30
        }
        
        try:
            with self.create_connection(device_params) as connection:
                if args.get('interface'):
                    cmd = f"show interface {args['interface']}"
                else:
                    cmd = "show interfaces status"
                
                output = connection.send_command(cmd)
                
                # Also get brief interface status
                brief_output = connection.send_command("show ip interface brief")
                
                result_text = f"Interface Information for {args['host']}:\n\n"
                result_text += "IP Interface Brief:\n"
                result_text += brief_output + "\n\n"
                result_text += "Detailed Interface Status:\n"
                result_text += output
                
                return {"content": [{"type": "text", "text": result_text}]}
        except Exception as e:
            return {"error": f"Failed to get interface info: {str(e)}"}

    def show_inventory(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Get device hardware inventory"""
        device_params = {
            'device_type': args.get('device_type', 'cisco_ios'),
            'host': args['host'],
            'username': args['username'],
            'password': args['password'],
            'timeout': 30
        }
        
        try:
            with self.create_connection(device_params) as connection:
                inventory = connection.send_command("show inventory")
                memory = connection.send_command("show memory summary")
                flash = connection.send_command("show flash:")
                
                result_text = f"Hardware Inventory for {args['host']}:\n\n"
                result_text += "Inventory:\n" + inventory + "\n\n"
                result_text += "Memory Summary:\n" + memory + "\n\n"  
                result_text += "Flash Contents:\n" + flash
                
                return {"content": [{"type": "text", "text": result_text}]}
        except Exception as e:
            return {"error": f"Failed to get inventory: {str(e)}"}

    def configure_interface(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Configure interface settings"""
        device_params = {
            'device_type': args.get('device_type', 'cisco_ios'),
            'host': args['host'],
            'username': args['username'],
            'password': args['password'],
            'timeout': 30
        }
        
        try:
            config_commands = [f"interface {args['interface']}"]
            
            if args.get('ip_address'):
                config_commands.append(f"ip address {args['ip_address']}")
                
            if args.get('description'):
                config_commands.append(f"description {args['description']}")
                
            config_commands.append("no shutdown")
            
            with self.create_connection(device_params) as connection:
                output = connection.send_config_set(config_commands)
                
                # Verify the configuration
                verify_output = connection.send_command(f"show interface {args['interface']}")
                
                result_text = f"Interface Configuration for {args['host']}:\n\n"
                result_text += "Commands executed:\n"
                for cmd in config_commands:
                    result_text += f"  {cmd}\n"
                result_text += f"\nConfiguration Output:\n{output}\n\n"
                result_text += f"Verification:\n{verify_output}"
                
                return {"content": [{"type": "text", "text": result_text}]}
        except Exception as e:
            return {"error": f"Failed to configure interface: {str(e)}"}

    def backup_config(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Backup device running configuration"""
        device_params = {
            'device_type': args.get('device_type', 'cisco_ios'),
            'host': args['host'],
            'username': args['username'],
            'password': args['password'],
            'timeout': 60
        }
        
        try:
            with self.create_connection(device_params) as connection:
                config = connection.send_command("show running-config")
                
                # Also get startup config for comparison
                startup_config = connection.send_command("show startup-config")
                
                result_text = f"Configuration Backup for {args['host']}:\n\n"
                result_text += "=== RUNNING CONFIGURATION ===\n"
                result_text += config + "\n\n"
                result_text += "=== STARTUP CONFIGURATION ===\n"
                result_text += startup_config
                
                return {
                    "content": [{"type": "text", "text": result_text}],
                    "metadata": {
                        "config_lines": len(config.split('\n')),
                        "backup_timestamp": self._get_timestamp()
                    }
                }
        except Exception as e:
            return {"error": f"Failed to backup config: {str(e)}"}

    def bulk_health_check(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Perform health checks on multiple devices concurrently"""
        devices = args.get('devices', [])
        
        def check_device(device):
            try:
                device_params = {
                    'device_type': device.get('device_type', 'cisco_ios'),
                    'host': device['host'],
                    'username': device['username'],
                    'password': device['password'],
                    'timeout': 15
                }
                
                with self.create_connection(device_params) as connection:
                    # Quick health check commands
                    version = connection.send_command("show version | include uptime")
                    memory = connection.send_command("show memory summary | include Processor")
                    cpu = connection.send_command("show processes cpu | include CPU")
                    
                    return {
                        'host': device['host'],
                        'status': 'UP',
                        'uptime': version.strip(),
                        'memory': memory.strip(),
                        'cpu': cpu.strip()
                    }
            except Exception as e:
                return {
                    'host': device.get('host', 'unknown'),
                    'status': 'DOWN',
                    'error': str(e)
                }
        
        # Use thread pool for concurrent checks
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            results = list(executor.map(check_device, devices))
        
        # Format results
        result_text = "Bulk Health Check Results:\n"
        result_text += "=" * 50 + "\n\n"
        
        up_count = 0
        down_count = 0
        
        for result in results:
            if result['status'] == 'UP':
                up_count += 1
                result_text += f"✅ {result['host']} - UP\n"
                result_text += f"   Uptime: {result['uptime']}\n"
                result_text += f"   Memory: {result['memory']}\n"
                result_text += f"   CPU: {result['cpu']}\n\n"
            else:
                down_count += 1
                result_text += f"❌ {result['host']} - DOWN\n"
                result_text += f"   Error: {result['error']}\n\n"
        
        result_text += f"Summary: {up_count} UP, {down_count} DOWN"
        
        return {
            "content": [{"type": "text", "text": result_text}],
            "metadata": {"up_count": up_count, "down_count": down_count}
        }

    def _extract_hostname(self, output: str) -> str:
        """Extract hostname from show version output"""
        for line in output.split('\n'):
            if 'uptime is' in line:
                return line.split()[0]
        return "Unknown"

    def _extract_ios_version(self, output: str) -> str:
        """Extract IOS version from show version output"""
        for line in output.split('\n'):
            if 'Cisco IOS' in line or 'IOS-XE' in line:
                return line.strip()
        return "Unknown"

    def _extract_uptime(self, output: str) -> str:
        """Extract uptime from show version output"""
        for line in output.split('\n'):
            if 'uptime is' in line:
                return line.split('uptime is')[1].strip()
        return "Unknown"

    def _extract_model(self, output: str) -> str:
        """Extract model from show version output"""
        for line in output.split('\n'):
            if 'cisco' in line.lower() and ('router' in line.lower() or 'switch' in line.lower()):
                return line.strip()
        return "Unknown"

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()

    def run(self):
        """Main server loop"""
        self.logger.info("Cisco Network MCP Server started")
        
        if len(sys.argv) > 1 and sys.argv[1] == '--health':
            print("Healthy", file=sys.stderr)
            return
        
        try:
            while True:
                try:
                    line = sys.stdin.readline()
                    if not line:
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
            self.logger.error(f"Fatal error: {e}")

if __name__ == "__main__":
    server = CiscoMCPServer()
    server.run()