FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt && \
    playwright install chromium

# Copy application code
COPY . .

# Create vault directory structure
RUN mkdir -p AI_Employee_Vault/{Inbox,Needs_Action,Plans,Pending_Approval,Approved,Rejected,Done,Logs,Briefings,Accounting}

# Create non-root user
RUN useradd -m -u 1000 aiemployee && chown -R aiemployee:aiemployee /app
USER aiemployee

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "from ai_employee.utils.validation import validate_config; exit(0 if validate_config() else 1)"

# Default command
CMD ["python", "-m", "ai_employee.orchestrator"]
