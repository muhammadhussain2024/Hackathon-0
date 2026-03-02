# Deployment Guide

## Local Development (Ubuntu/WSL)

### Prerequisites

- Python 3.13+
- Node.js 24+ (optional, for MCP servers)
- Git
- sqlite3

### Step 1: Clone and Setup

```bash
git clone <repo> ~/ai-employee
cd ~/ai-employee
chmod +x setup.sh
./setup.sh
```

### Step 2: Configure Credentials

```bash
# Copy .env template
cp .env.example .env

# Edit with your keys
nano .env
```

Required:
```bash
CLAUDE_API_KEY=sk-...
```

Optional:
```bash
GMAIL_CREDENTIALS=~/.config/ai-employee/gmail_credentials.json
WHATSAPP_CREDENTIALS=~/.config/ai-employee/whatsapp_session
```

### Step 3: Set Up Gmail (Optional)

```bash
# 1. Go to Google Cloud Console
# https://console.cloud.google.com

# 2. Create new project
# 3. Enable Gmail API
# 4. Create OAuth 2.0 credentials (Desktop app)
# 5. Download JSON

cp ~/Downloads/credentials.json ~/ai-employee/credentials.json

# 6. Test authentication
python -c "from ai_employee.watchers.gmail import GmailWatcher; w = GmailWatcher(); w.poll()"
```

### Step 4: Run Locally

**Manual (for development):**
```bash
python -m ai_employee.orchestrator
```

**Background (with logging):**
```bash
nohup python -m ai_employee.orchestrator > orchestrator.log 2>&1 &
nohup python -m ai_employee.watchdog > watchdog.log 2>&1 &
```

**With systemd (recommended):**
```bash
# Services installed by setup.sh are already configured
systemctl --user start ai-employee-watchdog
systemctl --user start ai-employee-orchestrator

# View logs
journalctl --user -u ai-employee-orchestrator -f
```

## Linux Server Deployment

### Prerequisites

- Ubuntu 22.04 LTS (or similar)
- Python 3.13
- Non-root user with sudo access

### Installation

```bash
# As regular user
cd ~
git clone <repo> ai-employee
cd ai-employee

# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3.13 python3.13-venv python3.13-dev

# Create virtual environment
python3.13 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Setup
chmod +x setup.sh
./setup.sh

# Install services
mkdir -p ~/.config/systemd/user
cp systemd/*.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable ai-employee-watchdog ai-employee-orchestrator
```

### Enable User Services (Persistent)

```bash
# Allow user services to run after logout
sudo loginctl enable-linger $USER

# Verify
sudo loginctl show-user $USER | grep Linger
```

### Start Services

```bash
systemctl --user start ai-employee-watchdog ai-employee-orchestrator

# Check status
systemctl --user status ai-employee-watchdog ai-employee-orchestrator

# View live logs
journalctl --user -u ai-employee-orchestrator -f
```

### Monitoring

```bash
# Check service status
systemctl --user is-active ai-employee-orchestrator

# Restart if needed
systemctl --user restart ai-employee-orchestrator

# View recent logs
journalctl --user -u ai-employee-orchestrator -n 50

# Export logs
journalctl --user -u ai-employee-orchestrator > ai-employee.log
```

## Docker Deployment

### Prerequisites

- Docker 24+
- Docker Compose 2.20+

### Dockerfile

Create `Dockerfile`:
```dockerfile
FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create vault directory
RUN mkdir -p AI_Employee_Vault/{Inbox,Needs_Action,Plans,Pending_Approval,Approved,Rejected,Done,Logs,Briefings,Accounting}

# Run orchestrator
CMD ["python", "-m", "ai_employee.orchestrator"]
```

### Docker Compose

Create `docker-compose.yml`:
```yaml
version: "3.8"

services:
  ai-employee:
    build: .
    container_name: ai-employee
    environment:
      - VAULT_PATH=/app/AI_Employee_Vault
      - CLAUDE_API_KEY=${CLAUDE_API_KEY}
      - GMAIL_CREDENTIALS=${GMAIL_CREDENTIALS:-credentials.json}
      - DRY_RUN=false
    volumes:
      - ./AI_Employee_Vault:/app/AI_Employee_Vault
      - ./credentials.json:/app/credentials.json:ro
      - ./.env:/app/.env:ro
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  watchdog:
    build: .
    container_name: ai-employee-watchdog
    environment:
      - VAULT_PATH=/app/AI_Employee_Vault
    volumes:
      - ./AI_Employee_Vault:/app/AI_Employee_Vault
    command: python -m ai_employee.watchdog
    restart: unless-stopped
    depends_on:
      - ai-employee
```

### Run with Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f ai-employee

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Cloud Deployment Options

### AWS ECS

```bash
# Create ECR repository
aws ecr create-repository --repository-name ai-employee

# Push image
docker tag ai-employee:latest <account>.dkr.ecr.<region>.amazonaws.com/ai-employee:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/ai-employee:latest

# Define ECS task definition
# Reference vault via EFS mount
# Store credentials in Secrets Manager
```

### Google Cloud Run

```bash
# Deploy as Cloud Run service
gcloud run deploy ai-employee \
  --source . \
  --platform managed \
  --set-env-vars CLAUDE_API_KEY=$CLAUDE_API_KEY \
  --memory 512Mi \
  --timeout 3600
```

### DigitalOcean App Platform

```bash
# Create app.yaml
cat > app.yaml <<EOF
name: ai-employee
services:
- name: orchestrator
  github:
    repo: your-org/ai-employee
    branch: main
  build_command: pip install -r requirements.txt
  run_command: python -m ai_employee.orchestrator
  envs:
  - key: CLAUDE_API_KEY
    scope: RUN_AND_BUILD_TIME
    value: ${CLAUDE_API_KEY}
EOF

# Deploy
doctl apps create --spec app.yaml
```

## Kubernetes Deployment

### Helm Chart Structure

```
chart/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── deployment.yaml
│   ├── configmap.yaml
│   ├── secret.yaml
│   ├── pvc.yaml
│   └── service.yaml
```

### values.yaml

```yaml
image:
  repository: ai-employee
  tag: latest
  pullPolicy: IfNotPresent

replicaCount: 1

vault:
  size: 10Gi
  storageClass: standard

env:
  DRY_RUN: "false"
  RATE_LIMIT_PER_MIN: "60"

secrets:
  claudeApiKey: ""
  gmailCredentials: ""
```

### Deploy

```bash
# Install chart
helm install ai-employee ./chart \
  --set secrets.claudeApiKey=$CLAUDE_API_KEY

# Upgrade
helm upgrade ai-employee ./chart

# View status
kubectl get pods
kubectl logs -f deployment/ai-employee
```

## Backup and Recovery

### Backup Vault

```bash
#!/bin/bash
BACKUP_DIR="/backup/ai-employee"
VAULT_PATH="$HOME/ai-employee/AI_Employee_Vault"

mkdir -p "$BACKUP_DIR"
tar czf "$BACKUP_DIR/vault-$(date +%Y-%m-%d-%H-%M-%S).tar.gz" "$VAULT_PATH"

# Keep only last 30 days
find "$BACKUP_DIR" -name "vault-*.tar.gz" -mtime +30 -delete
```

### Automated Backup (Cron)

```bash
# Add to crontab
0 2 * * * ~/ai-employee/scripts/backup-vault.sh
```

### Restore from Backup

```bash
tar xzf vault-2026-02-26-02-00-00.tar.gz -C ~/
```

## Monitoring and Observability

### Health Checks

```bash
# Check if orchestrator is running
systemctl --user status ai-employee-orchestrator

# Check logs for errors
journalctl --user -u ai-employee-orchestrator | grep -i error

# Monitor vault changes
watch "ls -la ~/ai-employee/AI_Employee_Vault/Done/ | tail -20"
```

### Metrics

Export to external monitoring:

```python
# In orchestrator
import time
metrics = {
    "tasks_processed": 0,
    "approvals_pending": 0,
    "last_run": time.time(),
}
# Export to Prometheus, CloudWatch, etc.
```

### Alerting

Configure alerts for:
- Service down (systemd auto-restart)
- API errors (check logs)
- Approval queue > 10 items
- Vault disk space low
- Missing credentials

## Troubleshooting

### Service Won't Start

```bash
# Check service status
systemctl --user status ai-employee-orchestrator

# Check Python environment
python -c "import ai_employee; print('OK')"

# Run with verbose output
python -m ai_employee.orchestrator --debug 2>&1 | head -50
```

### Missing Module

```bash
# Reinstall dependencies
source venv/bin/activate
pip install -r requirements.txt

# Verify import
python -c "from ai_employee.orchestrator import Orchestrator"
```

### Gmail Authentication Failed

```bash
# Remove and recreate token
rm token.json

# Re-authenticate
python -c "from ai_employee.watchers.gmail import GmailWatcher; w = GmailWatcher(); w._authenticate()"
```

### Vault Disk Full

```bash
# Check usage
du -sh ~/ai-employee/AI_Employee_Vault

# Archive old logs
gzip ~/ai-employee/AI_Employee_Vault/Logs/202[0-5]-*.json

# Move to backup storage
mv ~/ai-employee/AI_Employee_Vault/Logs/*.gz /backup/
```

## Maintenance

### Regular Tasks

- **Weekly**: Review approvals queue, check logs for errors
- **Monthly**: Update dependencies (`pip install -r requirements.txt --upgrade`)
- **Quarterly**: Rotate API credentials, test backup/restore
- **Yearly**: Full security audit, update Python version

### Dependency Updates

```bash
# Check for updates
pip list --outdated

# Update specific package
pip install --upgrade anthropic

# Update all (caution!)
pip install -r requirements.txt --upgrade
```

## Performance Tuning

### For High Volume

Increase cycle interval:
```python
orchestrator.persistence_loop(cycle_interval=60)  # 60 seconds instead of 30
```

Reduce rate limiting if running many tasks:
```bash
RATE_LIMIT_PER_MIN=120
```

### For Low Resource Systems

Use smaller retry backoff:
```python
@retry(initial_delay=0.1, backoff_factor=1.5)
```

Reduce simultaneous watchers (disable WhatsApp if not needed).
