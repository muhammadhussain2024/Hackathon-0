# Local-First Autonomous AI Employee (Digital FTE)

A production-grade autonomous AI Employee system that runs locally and autonomously processes tasks, generates reports, and coordinates actions with human-in-the-loop approval.

## 🎯 Features

- **Claude Code Integration**: Uses Claude 3.5 Sonnet for task planning and reasoning
- **Multi-Source Perception**: Gmail, WhatsApp, and file system watchers
- **Approval Workflow**: Sensitive actions require human approval
- **Persistent Loop**: Ralph-style task completion loops with state tracking
- **Weekly CEO Briefing**: Automatically generates executive summaries
- **Structured Logging**: JSON-based audit logs for all actions
- **Local-First**: Runs on Ubuntu/WSL with optional cloud deployment
- **Modular Architecture**: Clean separation of concerns (watchers, reasoning, actions, orchestration)

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────┐
│                   KNOWLEDGE LAYER                        │
│           Obsidian-style Markdown Vault                  │
│  (Needs_Action, Plans, Pending_Approval, Done, Logs)    │
└────────────────────┬─────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼────┐ ┌────▼──────┐ ┌──▼────────┐
│   WATCHERS │ │  REASONING│ │  ACTIONS  │
│            │ │            │ │           │
│ • Gmail    │ │ • Claude   │ │ • Email   │
│ • WhatsApp │ │ • Planner  │ │ • Files   │
│ • Files    │ │ • Briefer  │ │ • Events  │
└────────────┘ └────────────┘ └───────────┘
        │            │            │
        └────────────┼────────────┘
                     │
        ┌────────────▼────────────┐
        │   ORCHESTRATION LAYER   │
        │  (orchestrator.py)      │
        │  • Persistence loop     │
        │  • Task coordination    │
        │  • Scheduling           │
        └─────────────────────────┘
        
        ┌─────────────────────────┐
        │   SUPERVISION LAYER     │
        │   (watchdog.py)         │
        │  • Monitor processes    │
        │  • Auto-restart         │
        └─────────────────────────┘
```

## 📋 File Structure

```
ai-employee/
├── ai_employee/
│   ├── __init__.py
│   ├── orchestrator.py          # Main coordination engine
│   ├── watchdog.py              # Process supervisor
│   ├── watchers/                # Perception layer
│   │   ├── base.py
│   │   ├── gmail.py
│   │   ├── whatsapp.py
│   │   └── fs_watcher.py
│   ├── reasoning/               # Reasoning layer
│   │   ├── claude_integration.py
│   │   ├── planner.py
│   │   └── briefing.py
│   ├── actions/                 # Action layer
│   │   ├── mcp_client.py
│   │   ├── approval.py
│   │   ├── executor.py
│   │   └── __init__.py
│   ├── utils/                   # Utilities
│   │   ├── config.py
│   │   ├── logging.py
│   │   ├── retry.py
│   │   └── __init__.py
│   ├── tests/
│   │   └── test_retry.py
│   └── docs/
│       ├── ARCHITECTURE.md
│       ├── SECURITY.md
│       ├── DEPLOYMENT.md
│       └── EXAMPLES.md
├── AI_Employee_Vault/           # Knowledge base (vault)
│   ├── Inbox/
│   ├── Needs_Action/
│   ├── Plans/
│   ├── Pending_Approval/
│   ├── Approved/
│   ├── Rejected/
│   ├── Done/
│   ├── Logs/
│   ├── Briefings/
│   ├── Accounting/
│   ├── Dashboard.md
│   ├── Company_Handbook.md
│   └── Business_Goals.md
├── systemd/
│   ├── ai-employee-orchestrator.service
│   └── ai-employee-watchdog.service
├── setup.sh
├── requirements.txt
├── .env.example
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Node.js 24+ (for MCP servers, optional)
- Ubuntu/WSL or macOS

### Installation

1. **Clone and navigate to project:**
   ```bash
   cd ~/ai-employee
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Configure credentials:**
   ```bash
   cp .env.example .env
   # Edit .env with:
   # - CLAUDE_API_KEY (from Anthropic)
   # - GMAIL_CREDENTIALS (from Google Cloud)
   # - WHATSAPP_CREDENTIALS (optional)
   ```

3. **Set up Gmail API:**
   - Go to [Google Cloud Console](https://console.cloud.google.com)
   - Create OAuth 2.0 credentials
   - Download `credentials.json`
   - Place in project root

4. **Run manually (for testing):**
   ```bash
   python -m ai_employee.orchestrator
   ```

### systemd Service Installation

For continuous operation:

```bash
# Install services for current user
mkdir -p ~/.config/systemd/user
cp systemd/*.service ~/.config/systemd/user/

# Start services
systemctl --user daemon-reload
systemctl --user start ai-employee-watchdog
systemctl --user start ai-employee-orchestrator

# Enable auto-start on login
systemctl --user enable ai-employee-watchdog
systemctl --user enable ai-employee-orchestrator

# View logs
journalctl --user -u ai-employee-orchestrator -f
```

## 📖 Usage

### Adding Tasks Manually

1. **Create a markdown file** in `AI_Employee_Vault/Needs_Action/`:
   ```markdown
   ---
   source: manual
   priority: high
   ---
   
   Send invoice INV-123 to alice@example.com
   ```

2. Orchestrator will:
   - Read the task
   - Call Claude for planning
   - Create a structured plan in `Plans/`
   - If sensitive, request approval in `Pending_Approval/`
   - Execute approved actions

### Approving Sensitive Actions

1. Review files in `AI_Employee_Vault/Pending_Approval/`
2. Move approved files to `AI_Employee_Vault/Approved/`
3. Orchestrator automatically executes

### Monitoring

- **Dashboard**: `AI_Employee_Vault/Dashboard.md` (auto-updated every cycle)
- **Logs**: `AI_Employee_Vault/Logs/YYYY-MM-DD.json` (JSON audit trail)
- **Briefings**: `AI_Employee_Vault/Briefings/` (weekly CEO summaries)

### Weekly CEO Briefing

Generated automatically every Sunday at 9 AM, includes:
- Revenue summary from accounting data
- Completed tasks
- Identified bottlenecks
- Actionable recommendations

Access latest briefing in `AI_Employee_Vault/Briefings/`

## 🔐 Security

- **No Secrets in Vault**: All credentials stored in `.env` only
- **DRY_RUN Mode**: Test without making changes via `DRY_RUN=true`
- **Approval Workflow**: Sensitive actions (emails, payments, etc.) require approval
- **Audit Logging**: Every action logged to JSON with timestamp
- **Rate Limiting**: Configurable via `RATE_LIMIT_PER_MIN`
- **Auto-Retry**: Exponential backoff for transient failures

### Sensitive Actions (require approval)

- Sending emails
- Making payments
- Modifying personnel records
- Large file operations
- Schedule changes
- Third-party API calls

## 🧠 How It Works

### 1. Perception Cycle (Watchers)
- Gmail watcher checks for unread/important emails
- WhatsApp watcher monitors specific keywords
- File system watcher detects dropped files
- All generate markdown files in `Needs_Action/`

### 2. Reasoning Cycle (Claude)
- Reads files from `Needs_Action/`
- Sends to Claude for planning
- Claude generates structured plans with steps
- Plans written to `Plans/`

### 3. Approval Cycle
- Claude flags sensitive actions
- Creates approval request in `Pending_Approval/`
- Waits for human approval (move to `Approved/`)
- Non-sensitive tasks proceed immediately

### 4. Action Cycle (Execution)
- Reads `Approved/` folder
- Executes actions via MCP servers or local methods
- Logs all actions to JSON audit trail
- Moves completed tasks to `Done/`

### 5. Reporting Cycle (Weekly)
- Every Sunday, generates CEO briefing
- Analyzes revenue, bottlenecks, and completed tasks
- Writes markdown summary to `Briefings/`

## 🛠️ Configuration

Edit `.env`:

```bash
# Vault location
VAULT_PATH=/home/user/ai-employee/AI_Employee_Vault

# Claude API
CLAUDE_API_KEY=sk-...

# Gmail credentials (path to credentials.json)
GMAIL_CREDENTIALS=/path/to/credentials.json

# Testing mode (no destructive actions)
DRY_RUN=false

# Rate limiting
RATE_LIMIT_PER_MIN=60
```

## 📊 Monitoring & Logs

### View Real-Time Logs

```bash
# Via systemd
journalctl --user -u ai-employee-orchestrator -f

# Or watch log directory
watch -n 1 "tail AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json"
```

### Log Format (JSON)

```json
{
  "timestamp": "2026-02-26T10:02:00Z",
  "action_type": "email_send",
  "status": "ok",
  "details": {
    "recipient": "alice@example.com",
    "subject": "Invoice INV-123"
  }
}
```

### Dashboard

The `Dashboard.md` file shows:
- Active watchers
- Tasks awaiting action
- Pending approvals
- Completed tasks rundown

## 🔄 Persistence Loop (Ralph-Style)

The orchestrator implements a persistence loop:

```python
while conditions_not_met and iterations < max:
    # Process new needs
    # Handle approvals
    # Execute actions
    # Update state
    # Sleep briefly
    iterations += 1
```

This ensures:
- Tasks don't get lost
- System can recover from failures
- All work is logged
- Human always has visibility

## 🤖 Integration with MCP Servers

Configure MCP servers for extended capabilities:

### Email MCP
```bash
npm install -D @anthropic-sdk/mcp-gmail
```

### Browser MCP
```bash
npm install -D @anthropic-sdk/mcp-browser
```

### Calendar MCP
```bash
npm install -D @anthropic-sdk/mcp-google-calendar
```

## 🧪 Testing

Run unit tests:

```bash
pytest ai_employee/tests/
```

Run in dry-run mode:

```bash
DRY_RUN=true python -m ai_employee.orchestrator
```

## 🚨 Troubleshooting

### Services won't start
```bash
# Check systemd logs
journalctl --user -xe

# Verify Python environment
python -c "import ai_employee; print('OK')"
```

### Gmail watcher not working
- Verify `credentials.json` placed in project root
- Check `GMAIL_CREDENTIALS` in `.env`
- Ensure OAuth consent configured

### Claude API errors
- Verify `CLAUDE_API_KEY` is valid
- Check API rate limits
- Retry decorator will auto-backoff on transient errors

## 📚 Documentation

- [Architecture Deep Dive](ai_employee/docs/ARCHITECTURE.md)
- [Security Model](ai_employee/docs/SECURITY.md)
- [Deployment Guide](ai_employee/docs/DEPLOYMENT.md)
- [Examples](ai_employee/docs/EXAMPLES.md)

## 🎬 What's Next?

This system is extensible. Consider adding:

1. **Additional Watchers**
   - Slack integration
   - Jira automation
   - GitHub notifications

2. **Advanced Reasoning**
   - Multi-step planning
   - Dependency resolution
   - Resource optimization

3. **Enhanced Actions**
   - Database queries
   - Report generation
   - Invoice creation

4. **Cloud Deployment**
   - Docker containerization
   - Kubernetes orchestration
   - AWS Lambda integration

## 📝 License

MIT

## 🤝 Contributing

This is a reference implementation. Feel free to extend and customize for your needs.

---

**Status**: Production-ready for local deployment  
**Last Updated**: 2026-02-26  
**Version**: 0.1.0
