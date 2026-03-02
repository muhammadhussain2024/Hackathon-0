# Architecture Overview

## System Design

The Local-First Autonomous AI Employee implements a clean, modular architecture inspired by:
- **Ralph's Persistence Loop**: Ensures tasks never get lost
- **Agent-Driven Architecture**: Claude Code as planning engine
- **MCP Pattern**: Model Context Protocol for extensible actions
- **Local-First**: All data stored locally, cloud-optional

## Core Components

### 1. Knowledge Layer (Memory)

**Location**: `AI_Employee_Vault/` (Obsidian-style markdown)

Subdirectories:
- `Inbox/` - Raw incoming data
- `Needs_Action/` - Tasks awaiting processing
- `Plans/` - Structured task plans
- `Pending_Approval/` - Sensitive actions needing human approval
- `Approved/` - Approved actions ready for execution
- `Rejected/` - Rejected actions (audit trail)
- `Done/` - Completed tasks
- `Logs/` - JSON audit trails
- `Briefings/` - Weekly CEO summaries
- `Accounting/` - Financial data

**File Format**: YAML frontmatter + markdown content

```markdown
---
source: gmail
priority: high
timestamp: 2026-02-26T10:00:00Z
---

Task description here...
```

### 2. Perception Layer (Watchers)

**Files**: `ai_employee/watchers/*.py`

Three watcher types:

#### Gmail Watcher
- Uses Google API (OAuth 2.0)
- Monitors unread and starred messages
- Filters by keywords (invoice, urgent, payment)
- Creates one markdown per email
- Hash-based deduplication

#### WhatsApp Watcher
- Uses Playwright for browser automation
- Monitors specific chats
- Keyword filtering
- Requires manual login (QR code)

#### File System Watcher
- Monitors drop folder (`/tmp/ai_drop`)
- Copies files to `Needs_Action`
- Creates metadata markdown

**Base Class**: All watchers inherit from `BaseWatcher`
- Common interface: `poll()`, `write_markdown()`
- Built-in retry decorator
- DRY_RUN support
- Structured logging

### 3. Reasoning Layer (Claude Integration)

**Files**: `ai_employee/reasoning/*.py`

#### ClaudeClient
- Uses Anthropic API (Claude 3.5 Sonnet)
- Two main methods:
  - `plan()` - Analyzes task, returns JSON plan
  - `analyze_briefing()` - Generates CEO summary

Response format:
```json
{
  "title": "Send invoice",
  "plan": ["step 1", "step 2"],
  "sensitive": true,
  "estimated_duration": "5 minutes",
  "dependencies": [],
  "notes": "Requires payment confirmation"
}
```

#### Planner
- Reads `Needs_Action/` directory
- For each file, calls `ClaudeClient.plan()`
- Creates structured YAML plan files
- Detects sensitive actions:
  - Financial transactions
  - Security-related tasks
  - Personnel decisions
  - Third-party notifications

#### CEO Briefing Generator
- Runs weekly (Sunday 9 AM)
- Aggregates metrics:
  - Revenue from accounting data
  - Completed tasks
  - Identified bottlenecks
  - Dashboard annotations
- Calls Claude to generate summary
- Saves to `Briefings/YYYY-MM-DD_Monday_Briefing.md`

### 4. Action Layer (Execution)

**Files**: `ai_employee/actions/*.py`

#### Approval Workflow
```
SENSITIVE ACTION
    ↓
Create file in Pending_Approval/
    ↓
Human reviews
    ↓
Move to Approved/ (approve) or Rejected/ (deny)
    ↓
ActionExecutor processes
    ↓
Log to audit trail
    ↓
Move to Done/
```

#### ActionExecutor
Methods:
- `execute_email_send()` - Email via MCP
- `execute_file_operation()` - File ops
- `execute_calendar_event()` - Calendar via MCP

All actions:
- Logged to JSON with timestamp
- Support DRY_RUN mode
- Include error handling & logging

### 5. Orchestration Layer

**File**: `ai_employee/orchestrator.py`

Main loop:
```python
while not done and iterations < max:
    # Process new needs
    planner.process_all()
    
    # Consume approvals
    for approved_item in approvals.consume():
        executor.execute(approved_item)
    
    # Update status
    update_dashboard()
    
    # Check scheduled tasks
    schedule.run_pending()
    
    sleep(cycle_interval)
```

Features:
- **Persistence Loop**: Ralph-style completion tracking
- **Scheduling**: Uses `schedule` library for recurring tasks
- **State Management**: Tracks iteration count and task progress
- **Dashboard Updates**: Live status in `Dashboard.md`
- **Graceful Shutdown**: Catches signals for clean exit

### 6. Supervision Layer

**File**: `ai_employee/watchdog.py`

Responsibilities:
- Monitor watcher processes
- Detect crashes and auto-restart
- PID tracking
- Graceful shutdown
- Signal handling (SIGTERM, SIGINT)

Restart logic:
1. Check process status every 5 seconds
2. If crashed, wait for cooldown (10 sec default)
3. Restart watcher process
4. Log restart events

## Data Flow

```
EMAIL ARRIVES (Gmail)
    ↓
[Gmail Watcher] creates markdown in Needs_Action/
    ↓
[Orchestrator] detects new file
    ↓
[Planner] reads file, calls Claude
    ↓
Claude returns plan with sensitive=true
    ↓
[Planner] creates approval request in Pending_Approval/
    ↓
HUMAN REVIEWS & APPROVES
    ↓
User moves file to Approved/
    ↓
[ActionExecutor] processes approved item
    ↓
[Executor] sends email via MCP server
    ↓
[Executor] logs action to JSON audit trail
    ↓
[Orchestrator] moves task to Done/
    ↓
[Dashboard] updates with completion status
```

## Error Handling

### Retry Decorator
```python
@retry(
    exceptions=(ConnectionError, ValueError),
    max_attempts=3,
    initial_delay=1.0,
    backoff_factor=2.0
)
def external_api_call():
    ...
```

- Exponential backoff: delay * backoff_factor each attempt
- Logs each retry with delay value
- Max attempts configurable per function

### Graceful Degradation
- Watcher failures don't crash orchestrator
- Try/except in main loop with logging
- Failed actions logged but don't block future cycles
- Manual review queue for problematic tasks

### Recovery
- Processes auto-restart via watchdog
- Tasks in Pending_Approval stay queued
- No data loss (all state in vault)
- Orchestrator can resume from any cycle point

## Configuration

### Environment Variables (.env)

```
VAULT_PATH=/home/user/ai-employee/AI_Employee_Vault
CLAUDE_API_KEY=sk-...
GMAIL_CREDENTIALS=/path/to/credentials.json
DRY_RUN=false
RATE_LIMIT_PER_MIN=60
LOG_DIR=<auto from VAULT_PATH>
```

### Systemd Services

Two services for production:
1. `ai-employee-watchdog.service` - Supervises watchers
2. `ai-employee-orchestrator.service` - Main engine

Installed to `~/.config/systemd/user/` for user-level execution.

## Extension Points

Building additional capabilities:

### New Watcher
1. Subclass `BaseWatcher`
2. Implement `poll()` method
3. Call `self.write_markdown(filename, content)`
4. Register in watchdog.py

### New Action
1. Add method to `ActionExecutor`
2. Log via `self._log_action()`
3. Update `Planner` to recognize this action type
4. Add to approval rules if sensitive

### New Reasoning Capability
1. Add method to `ClaudeClient`
2. Implement new analysis/planning logic
3. Integrate into `Planner` or `BriefingGenerator`

## Performance Considerations

- **Cycle Time**: 30 seconds default (configurable)
- **File I/O**: Local SSD for instant vault access
- **Claude API**: Rate limiting via `RATE_LIMIT_PER_MIN`
- **Memory**: Minimal - watchers are independent processes
- **Concurrency**: Sequential processing (no parallelization needed yet)

## Security Model

See [SECURITY.md](SECURITY.md) for detailed security architecture.

Summary:
- Credentials in `.env` only (never in vault)
- Approval workflow for sensitive actions
- JSON audit trail for all operations
- DRY_RUN mode for safe testing
- Role-based approval thresholds (future)
