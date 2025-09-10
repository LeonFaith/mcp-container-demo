# Docker + MCP Mastery Guide for Network Engineers

## 🎯 Learning Path Summary

### **Phase 1: Foundation (Week 1-2)**
- [x] Docker basics and networking concepts
- [x] Container security and resource management
- [x] Basic MCP server creation
- [x] Network tools containerization

### **Phase 2: Practical Application (Week 3-4)**
- [x] Advanced MCP servers with network automation
- [x] Integration with existing network tools
- [x] Monitoring and observability
- [x] Production deployment patterns

### **Phase 3: Mastery (Week 5-6)**
- [x] Enterprise-grade security implementations
- [x] High availability and scaling
- [x] Custom protocol implementations
- [x] Advanced troubleshooting

## 🚀 **Getting Started Commands**

```bash
# Clone your lab environment
cd /Users/leonwang/netops-lab/mcp-container-demo

# Start with basic networking
./practical-examples.sh

# Launch advanced monitoring stack
docker-compose -f docker-compose.advanced.yml up -d

# Build and test Cisco automation
docker build -f Dockerfile.cisco -t cisco-mcp .
```

## 🔧 **Best Practices for Network Engineers**

### **1. Security First**
```dockerfile
# Always use non-root users
FROM python:3.11-alpine
RUN adduser -D -s /bin/sh netops
USER netops

# Limit capabilities
security_opt:
  - no-new-privileges:true
cap_drop:
  - ALL
cap_add:
  - NET_RAW  # Only what you need
```

### **2. Resource Management** 
```yaml
deploy:
  resources:
    limits:
      memory: 256M      # Prevent memory exhaustion
      cpus: '0.5'       # Limit CPU usage
    reservations:
      memory: 128M      # Guarantee minimum resources
```

### **3. Network Isolation**
```yaml
networks:
  management:
    driver: bridge
    ipam:
      config:
        - subnet: 10.0.1.0/24  # Management network
  
  production:
    driver: bridge
    ipam:
      config:
        - subnet: 10.0.2.0/24  # Production traffic
```

### **4. Monitoring & Logging**
```python
import logging
import sys

# Structured logging for better troubleshooting
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr),
        logging.FileHandler('/app/logs/mcp-server.log')
    ]
)
```

## 🐛 **Troubleshooting Guide**

### **Common Docker Issues**

#### **Problem: Container can't access network devices**
```bash
# Solution: Add network capabilities
docker run --cap-add=NET_RAW --cap-add=NET_ADMIN your-image

# Or in docker-compose:
cap_add:
  - NET_RAW
  - NET_ADMIN
```

#### **Problem: Permission denied for network operations**
```bash
# Check container user
docker exec -it container-name whoami

# Run with correct privileges
docker run --privileged your-image  # Use sparingly!

# Better: Use specific capabilities
docker run --cap-add=NET_ADMIN your-image
```

#### **Problem: Container networking issues**
```bash
# Debug container networking
docker exec -it container-name ip addr show
docker exec -it container-name route -n
docker network inspect bridge

# Test connectivity
docker exec -it container-name ping 8.8.8.8
```

### **Common MCP Server Issues**

#### **Problem: MCP server not responding**
```bash
# Check if server is running
docker logs mcp-server-container

# Test JSON-RPC manually
echo '{"method": "tools/list"}' | docker exec -i container python3 /app/server.py

# Check server health
curl http://localhost:8000/health  # If health endpoint exists
```

#### **Problem: Authentication failures with network devices**
```python
# Debug SSH connections
import logging
logging.getLogger("paramiko").setLevel(logging.DEBUG)

# Test credentials separately
from netmiko import ConnectHandler
device = {
    'device_type': 'cisco_ios',
    'host': 'router-ip',
    'username': 'admin',
    'password': 'password'
}

try:
    connection = ConnectHandler(**device)
    print("Connection successful!")
except Exception as e:
    print(f"Connection failed: {e}")
```

#### **Problem: Slow network operations**
```python
# Add timeouts and parallel processing
import concurrent.futures

def ping_hosts_parallel(hosts):
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        results = executor.map(ping_host, hosts)
    return list(results)

# Set appropriate timeouts
device_params = {
    'timeout': 30,          # Connection timeout
    'session_timeout': 60,  # Command timeout
    'keepalive': 30         # Keep connection alive
}
```

## 🏗️ **Production Deployment Patterns**

### **1. High Availability Setup**
```yaml
version: '3.8'
services:
  mcp-server:
    image: your-mcp-server:latest
    deploy:
      replicas: 3
      restart_policy:
        condition: on-failure
        max_attempts: 3
      update_config:
        parallelism: 1
        delay: 10s
```

### **2. Load Balancing**
```yaml
nginx-lb:
  image: nginx:alpine
  ports:
    - "80:80"
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf
  depends_on:
    - mcp-server
```

### **3. Secret Management**
```yaml
services:
  mcp-server:
    image: your-mcp-server
    secrets:
      - network_credentials
    environment:
      - CREDENTIALS_FILE=/run/secrets/network_credentials

secrets:
  network_credentials:
    file: ./secrets/credentials.json
```

## 📈 **Performance Optimization**

### **1. Container Optimization**
```dockerfile
# Multi-stage builds for smaller images
FROM python:3.11-alpine as builder
RUN pip install --user netmiko napalm

FROM python:3.11-alpine
COPY --from=builder /root/.local /root/.local
```

### **2. Network Performance**
```python
# Connection pooling for network devices
class ConnectionPool:
    def __init__(self, max_connections=10):
        self._connections = {}
        self._max_connections = max_connections
    
    def get_connection(self, device_params):
        key = f"{device_params['host']}:{device_params['username']}"
        if key not in self._connections:
            self._connections[key] = ConnectHandler(**device_params)
        return self._connections[key]
```

### **3. Monitoring & Metrics**
```python
# Add timing metrics
import time
from functools import wraps

def timing_metric(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        duration = time.time() - start_time
        logging.info(f"{func.__name__} took {duration:.2f} seconds")
        return result
    return wrapper
```

## 🎓 **Next Steps for Mastery**

### **Advanced Topics to Explore:**
1. **Kubernetes Deployment**: Scale MCP servers with K8s
2. **Service Mesh Integration**: Istio/Linkerd for MCP communication
3. **Custom Protocols**: Implement NETCONF/RESTCONF MCP servers
4. **AI/ML Integration**: Network anomaly detection via MCP
5. **Multi-cloud Networking**: Cross-cloud network automation

### **Recommended Reading:**
- Docker Networking Deep Dive
- Network Automation with Python (Jason Edelman)
- Site Reliability Engineering (Google)
- Building Microservices (Sam Newman)

### **Practice Labs:**
1. Build MCP server for Juniper devices
2. Create network topology discovery service
3. Implement network change management workflow
4. Build real-time network monitoring dashboard

## 🏆 **You're Now Ready For:**
- ✅ Production MCP server deployments
- ✅ Enterprise network automation
- ✅ Advanced Docker networking scenarios
- ✅ Integration with existing network tools
- ✅ Troubleshooting complex containerized network services

**Congratulations! You've mastered Docker + MCP for network engineering! 🎉**