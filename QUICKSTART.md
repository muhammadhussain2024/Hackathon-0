# Quick Start Guide

Get the AI Employee running in 5 minutes.

## 1. Prerequisites

- Python 3.10+ (3.13 recommended)
- Linux/macOS/WSL
- Claude API key from [Anthropic](https://console.anthropic.com) (optional for test mode)

### Python environment

We recommend using a virtual environment to isolate dependencies.

## 2. Install

```bash
# Clone the repository
git clone <repo> ~/ai-employee
cd ~/ai-employee

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Run setup script (creates vault, services, etc.)
chmod +x setup.sh
./setup.sh
```

## 3. Configure

```bash
# Edit .env
nano .env

# Add your Claude API key
CLAUDE_API_KEY=sk-...
```

## 4. Test

You can exercise the system without external credentials by running in
**test mode**. This will create a fake task, process it, and move it to the
`Done/` folder.

```bash
# virtualenv should be active
python -m ai_employee --test
```

No CLAUDE_API_KEY is required; the project automatically enables test and
dry‑run behavior when invoked this way. Look for a log message:
```
Test task processed successfully
```

## 5. Run Continuously

**Option A: Manual**
```bash
python -m ai_employee.orchestrator &
```

**Option B: systemd (Recommended)**
```bash
systemctl --user start ai-employee-watchdog
systemctl --user start ai-employee-orchestrator

# View logs
journalctl --user -u ai-employee-orchestrator -f
```

## 6. Add First Task

Create file: `AI_Employee_Vault/Needs_Action/test_task.md`

```markdown
---
source: manual
priority: high
---

Send welcome email to test@example.com saying "Hello from AI Employee"
```

Watch as the system:
1. Reads the task
2. Calls Claude for planning
3. Flags as sensitive (email sending)
4. Creates approval request
5. Waits for approval

## 7. Approve and Execute

```bash
# Move to approved
mv AI_Employee_Vault/Pending_Approval/test_task.md \
   AI_Employee_Vault/Approved/

# System automatically executes next cycle
```

## 8. Monitor

Check dashboard:
```bash
cat AI_Employee_Vault/Dashboard.md
```

View logs:
```bash
tail -f AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json
```

## Common Commands

```bash
# Check status
systemctl --user status ai-employee-{orchestrator,watchdog}

# Restart
systemctl --user restart ai-employee-orchestrator

# Stop
systemctl --user stop ai-employee-{orchestrator,watchdog}

# View recent logs
journalctl --user -u ai-employee-orchestrator -n 50

# Enable auto-start on login
systemctl --user enable ai-employee-watchdog ai-employee-orchestrator
```

## Troubleshooting

**Services don't start:**
```bash
# Check for errors
systemctl --user status ai-employee-orchestrator
journalctl --user -xe
```

**ImportError after changes:**
```bash
# Reinstall package
pip install -e .
```

**Vault not updating:**
```bash
# Check permissions
ls -la AI_Employee_Vault/
chmod -R 755 AI_Employee_Vault/
```

## Next Steps

- Enable Gmail watcher: [GMAIL_CREDENTIALS.md](GMAIL_CREDENTIALS.md)
- Read architecture: [../docs/ARCHITECTURE.md](../ai_employee/docs/ARCHITECTURE.md)
- Explore examples: [../docs/EXAMPLES.md](../ai_employee/docs/EXAMPLES.md)
- Deploy to cloud: [../docs/DEPLOYMENT.md](../ai_employee/docs/DEPLOYMENT.md)
