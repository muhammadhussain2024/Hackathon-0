# Examples

This document provides concrete examples of the AI Employee in action.

## Example 1: Simple Task (Auto-Execute)

### Input
Create file: `AI_Employee_Vault/Needs_Action/task_001.md`

```markdown
---
source: manual
priority: normal
---

List all files in the accounting folder that are older than 30 days
and create a summary report.
```

### Process

1. Orchestrator reads file
2. Sends to Claude for planning
3. Claude returns plan (not sensitive, routine task)
4. Planner creates plan file: `Plans/plan_task_001.md`
5. Task auto-executes (no approval needed)
6. Completed file moved to `Done/task_001.md`

### Output
- **Plan**: `AI_Employee_Vault/Plans/plan_task_001.md`
- **Done**: `AI_Employee_Vault/Done/task_001.md`
- **Logs**: Entry in `AI_Employee_Vault/Logs/YYYY-MM-DD.json`

---

## Example 2: Sensitive Task (Requires Approval)

### Input
Create file: `AI_Employee_Vault/Needs_Action/payment_001.md`

```markdown
---
source: manual
priority: high
---

Send payment confirmation email to bob@acmecorp.com for Invoice #2024-001
Amount: $50,000
Reference: Contract renewal Q1 2026
```

### Process

1. Orchestrator reads file
2. Sends to Claude for planning
3. Claude detects financial/communication = sensitive ✓
4. Planner creates approval request: `Pending_Approval/payment_001.md`
5. **WAITING FOR HUMAN APPROVAL**

### Approval File
`AI_Employee_Vault/Pending_Approval/payment_001.md`

```markdown
---
title: Send payment confirmation - Invoice #2024-001
status: pending
sensitive: true
action_type: financial_communication
created: 2026-02-26T10:30:00Z
amount: 50000
recipient: bob@acmecorp.com
---

## Approval Request

**Action Type**: Send Payment Confirmation Email

**Recipient**: bob@acmecorp.com

**Amount**: $50,000 USD

**Invoice**: #2024-001

**Reference**: Contract renewal Q1 2026

---

**TO APPROVE**: Move this file to `Approved/`

**TO REJECT**: Move to `Rejected/` with rejection reason
```

### Approval Steps

1. Administrator reviews file in `Pending_Approval/`
2. Verifies amount, recipient, and reasoning
3. Moves to `Approved/payment_001.md`

```bash
# Command
mv AI_Employee_Vault/Pending_Approval/payment_001.md \
   AI_Employee_Vault/Approved/payment_001.md
```

### Execution

Next cycle, Orchestrator:
1. Finds file in `Approved/`
2. Calls ActionExecutor
3. Sends email via MCP server
4. Logs action to JSON
5. Moves to `Done/payment_001.md`

### Audit Trail
Entry in `AI_Employee_Vault/Logs/2026-02-26.json`:

```json
{"timestamp": "2026-02-26T10:31:00Z", "action_type": "email_send", "status": "ok", "details": {"recipient": "bob@acmecorp.com", "subject": "Payment Confirmation - Invoice #2024-001", "amount": 50000}}
```

---

## Example 3: CEO Weekly Briefing

### Automatic Generation

**When**: Every Sunday at 9:00 AM (via systemd timer)

**Triggers**: `ai-employee-briefing.timer` → `ai-employee-briefing.service`

### Generated File
`AI_Employee_Vault/Briefings/2026-03-03_Monday_Briefing.md`

```markdown
---
title: CEO Weekly Briefing
generated: 2026-03-02T09:00:00Z
revenue: 156320.50
bottleneck_count: 1
tasks_completed: 52
---

# AI Employee Weekly Briefing
**Period**: Feb 24 - Mar 2, 2026

## Executive Summary

**Total Tasks Processed**: 52  
**Revenue Processed**: $156,320.50  
**System Uptime**: 99.7%  
**Average Response Time**: 2.1 hours

## Financial Summary

| Metric | Value |
|--------|-------|
| Invoices Sent | 8 |
| Payments Processed | 6 |
| Total Revenue | $156,320.50 |
| Avg Invoice Amount | $19,540 |

## Completed Tasks

- ✓ Weekly accounting reconciliation
- ✓ 8 payment confirmations sent
- ✓ 12 customer inquiries responded
- ✓ Q1 planning documents reviewed
- ✓ 23 routine operational tasks

## Bottlenecks & Issues

### Critical
None

### Warning
1. **Gmail API quota**: 85% of daily quota used on Wednesday
   - Cause: High volume of incoming emails (156 messages)
   - Action: Increased filtering to reduce duplicate processing

## Recommendations

### Immediate Actions
- Schedule additional approval review time - 15 items pending as of Friday
- Update WhatsApp keywords to reduce false positives

### Process Improvements
- Implement role-based approval thresholds (payments >$100k require CFO)
- Auto-approve routine invoices below $5,000 threshold

### Strategic Opportunities
- Enable calendar integration for meeting automation (2x efficiency gain)
- Implement batch processing for invoices (3x faster)

## Upcoming Deadlines

- **Mar 15**: Q1 revenue reporting due
- **Mar 20**: Annual compliance audit
- **Mar 31**: Contract renewals for 5 clients
- **Apr 1**: Fiscal year planning starts

## System Health

- CPU Usage: 2-4% average
- Memory: 128MB average
- Storage: 2.1GB (Vault + Logs)
- Watchers: All healthy
- API Rate Limit: 45/60 used
```

---

## Example 4: Gmail Watcher Integration

### Scenario: Incoming Email

**Gmail**: `alice@clients.com` sends email with subject "Invoice #5024 needs approval"

### Process

1. Gmail Watcher polls every 5 minutes
2. Finds unread, important email
3. Creates file: `AI_Employee_Vault/Needs_Action/gmail_ABC123_1709033400.md`

### Generated File

```markdown
---
source: gmail
message_id: ABC123
from: alice@clients.com
subject: Invoice #5024 needs approval
received: 2026-02-26T14:30:00Z
---

Hi there,

We've prepared Invoice #5024 for the Q1 2026 consulting services.
Amount: $35,000
Can you send this to our accounting team for processing?

Thanks!
Alice
```

4. Orchestrator processes automatically
5. Claude plans how to handle
6. Creates approval if needed
7. Waits for human decision

---

## Example 5: Using Approval Rejection

### Scenario: Rejecting an Approval

File in `Pending_Approval/payment_002.md` looks suspicious (wrong recipient).

### Rejection Steps

1. Move to `Rejected/`:
   ```bash
   mv Pending_Approval/payment_002.md Rejected/payment_002.md
   ```

2. Add rejection reason (edit file):
   ```markdown
   ---
   title: Send payment - REJECTED
   status: rejected
   rejected_by: admin
   rejected_at: 2026-02-26T15:00:00Z
   reason: |
     Wrong recipient email detected. 
     Recipient was 'bob@wrong-domain.com' instead of 'bob@correct-corp.com'.
     Task needs to be resubmitted with correct details.
   ---
   ```

3. File stays in `Rejected/` for audit trail
4. Original task stays in `Needs_Action/` for reprocessing
5. Administrator notified via logs

---

## Example 6: System Status Check

### Viewing Current Status

```bash
# Dashboard
cat AI_Employee_Vault/Dashboard.md

# Today's logs
tail -f AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json

# Count tasks by status
echo "Tasks waiting: $(ls AI_Employee_Vault/Needs_Action | wc -l)"
echo "Pending approval: $(ls AI_Employee_Vault/Pending_Approval | wc -l)"
echo "Completed: $(ls AI_Employee_Vault/Done | wc -l)"
```

### Output

```
Tasks waiting: 3
Pending approval: 2
Completed: 47
```

---

## Example 7: Programmatic Access

### Python Integration

```python
from ai_employee.orchestrator import Orchestrator
from ai_employee.reasoning.planner import Planner
from ai_employee.reasoning.claude_integration import ClaudeClient
from pathlib import Path

# Get current status
done_tasks = list(Path("AI_Employee_Vault/Done").glob("*.md"))
print(f"Completed tasks this week: {len(done_tasks)}")

# Get Claude plan for a task
client = ClaudeClient()
task_text = "Generate monthly revenue report"
plan = client.plan(task_text)
print(f"Plan: {plan}")

# Run one orchestration cycle
orch = Orchestrator()
orch.run_once()

# Generate briefing on-demand
from ai_employee.reasoning.briefing import CEOBriefingGenerator
briefer = CEOBriefingGenerator()
path = briefer.generate()
print(f"Briefing generated: {path}")
```

---

## Example 8: Dry-Run Testing

### Scenario: Test without side effects

```bash
# Enable dry-run mode
export DRY_RUN=true

# Run orchestrator
python -m ai_employee.orchestrator

# Check logs - actions show as "dry_run" status
tail AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json
```

### Expected Output

```json
{"timestamp": "2026-02-26T16:00:00Z", "action_type": "email_send", "status": "dry_run", "details": {"recipient": "test@example.com"}}
```

Actions are logged but not executed, useful for:
- Testing approval workflow
- Validating Claude plans
- Training administrators

---

## Example 9: Error Recovery

### Scenario: Task Fails

1. Task in `Needs_Action/failed_task.md`
2. Claude planning succeeds
3. Action fails (e.g., email API down)
4. Error logged to audit trail
5. Task stays in queue for retry

### Logs Show

```json
{"timestamp": "2026-02-26T17:00:00Z", "action_type": "email_send", "status": "error", "error": "Connection timeout", "details": {"recipient": "alice@example.com"}}
```

### Recovery

- Retry decorator auto-retries with exponential backoff
- Max 3 attempts before manual review required
- Failed items stay in queue, don't block pipeline

---

## Example 10: Full Workflow Diagram

```
EMAIL ARRIVES
    ↓
Gmail Watcher creates: Needs_Action/gmail_ABC_1234.md
    ↓
Orchestrator detects new file
    ↓
Planner calls Claude for analysis
    ↓
Claude returns: plan + sensitive=true
    ↓
Is sensitive?
    ├→ YES: Create Pending_Approval/gmail_ABC_1234.md
    │       ↓
    │       ADMIN REVIEWS & DECIDES
    │       ↓
    │       Move to Approved/ or Rejected/
    │       ↓
    │       If Approved:
    │           ↓
    │           ActionExecutor sends email
    │           ↓
    │           Logs to JSON audit trail
    │           ↓
    └→ Move to Done/
    └→ NO: Auto-execute
            ↓
            ActionExecutor processes task
            ↓
            Log action
            ↓
            Move to Done/
            ↓
Dashboard updates
    ↓
Next cycle begins
```

---

See [WORKFLOW_EXAMPLES.md](WORKFLOW_EXAMPLES.md) for code examples and [ARCHITECTURE.md](ARCHITECTURE.md) for technical details.
