# Docker Networking Lab for Network Engineers

## Lab 1: Container Networking Basics

### 1.1 Understanding Docker Networks
```bash
# List all networks
docker network ls

# Inspect the default bridge network
docker network inspect bridge

# Create a custom network
docker network create --driver bridge netops-lab
docker network create --driver bridge --subnet=192.168.100.0/24 custom-subnet
```

### 1.2 Network Tools Container
```bash
# Run a container with network tools
docker run -it --rm --name nettools alpine/linux-amd64:edge sh

# Inside container, install tools:
apk add --no-cache curl wget nmap tcpdump iperf3 bind-tools
```

### 1.3 Multi-Container Networking
```bash
# Start two containers on same network
docker run -d --name web1 --network netops-lab nginx:alpine
docker run -d --name web2 --network netops-lab nginx:alpine

# Test connectivity between containers
docker exec web1 ping web2
docker exec web1 nslookup web2
```

## Lab 2: Network Monitoring Container

### 2.1 SNMP Monitoring Setup
```dockerfile
FROM alpine:latest
RUN apk add --no-cache net-snmp-tools python3 py3-pip
COPY snmp-monitor.py /app/
WORKDIR /app
CMD ["python3", "snmp-monitor.py"]
```

### 2.2 Port Mirroring and Traffic Analysis
```bash
# Run tcpdump in container with host network access
docker run --rm -it --net=host --privileged \
  alpine/linux-amd64 tcpdump -i any -n host 8.8.8.8
```

## Lab 3: Network Automation Tools

### 3.1 Ansible Network Container
```dockerfile
FROM python:3.9-alpine
RUN pip install ansible netmiko napalm
COPY playbooks/ /ansible/
WORKDIR /ansible
CMD ["ansible-playbook", "--version"]
```

### 3.2 Network Configuration Management
```bash
# Mount config files and run automation
docker run -v $(pwd)/configs:/configs \
  -v $(pwd)/inventory:/inventory \
  ansible-network ansible-playbook -i /inventory site.yml
```

## Lab 4: Network Performance Testing

### 4.1 iPerf3 Performance Testing
```bash
# Start iperf3 server
docker run -d --name iperf-server --network netops-lab \
  -p 5201:5201 networkstatic/iperf3 -s

# Run client test
docker run --rm --network netops-lab \
  networkstatic/iperf3 -c iperf-server -t 30
```

### 4.2 Network Latency Testing
```bash
# Custom ping container with statistics
docker run --rm alpine/linux-amd64 sh -c \
  'ping -c 100 8.8.8.8 | tail -3'
```

## Lab 5: Security and Monitoring

### 5.1 Network Security Scanning
```bash
# Nmap security scanning
docker run --rm -it --net=host \
  instrumentisto/nmap -sS -O target_network/24
```

### 5.2 Traffic Monitoring Dashboard
```yaml
# docker-compose.yml for monitoring stack
version: '3.8'
services:
  prometheus:
    image: prom/prometheus
    ports: ['9090:9090']
  
  grafana:
    image: grafana/grafana
    ports: ['3000:3000']
    
  snmp-exporter:
    image: prom/snmp-exporter
    ports: ['9116:9116']
```