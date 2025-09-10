# Use Python slim image for smaller size
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies needed for network tools
RUN apt-get update && apt-get install -y \
    iputils-ping \
    dnsutils \
    net-tools \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy the MCP server
COPY mcp-server.py /app/

# Make the server executable
RUN chmod +x /app/mcp-server.py

# Create a non-root user for security
RUN useradd --create-home --shell /bin/bash mcpuser && \
    chown -R mcpuser:mcpuser /app

# Switch to non-root user
USER mcpuser

# Health check to ensure the server is responsive
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import subprocess; subprocess.run(['python3', '/app/mcp-server.py', '--health'], check=True)" || exit 1

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV MCP_SERVER_NAME="network-tools"

# Expose the port (though MCP often uses stdin/stdout)
EXPOSE 8000

# Default command
CMD ["python3", "/app/mcp-server.py"]