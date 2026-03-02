"""Complete end-to-end workflow example showing all system components."""

# Example 1: Full Task Workflow
# =============================

# 1. Email arrives from Gmail watcher
# File created: AI_Employee_Vault/Needs_Action/gmail_msg123_1234567890.md
"""
---
source: gmail
message_id: msg123
from: alice@example.com
subject: Invoice #5000 needs approval
received: 2026-02-26T10:00:00Z
---

Hi there, we need to send Invoice #5000 to our client for $50,000.
Can you process this?
"""

# 2. Orchestrator reads and sends to Claude
# Claude analyzes and returns:
"""
{
  "title": "Process and send invoice #5000",
  "plan": [
    "1. Verify invoice amount and recipient",
    "2. Generate payment terms document",
    "3. Send to client alice@example.com",
    "4. Update accounting ledger"
  ],
  "sensitive": true,
  "estimated_duration": "10 minutes",
  "dependencies": [],
  "notes": "Large transaction requires approval"
}
"""

# 3. Planner detects sensitive=true, creates approval
# File created: AI_Employee_Vault/Pending_Approval/gmail_msg123_1234567890.md
"""
---
title: Process and send invoice #5000
status: pending
sensitive: true
created: 2026-02-26T10:01:00Z
action_type: financial_process
details:
  invoice_amount: 50000
  recipient: alice@example.com
requires_approval: true
approved_by: null
---

**Action**: Process and send invoice #5000

**Amount**: $50,000 USD

**Recipient**: alice@example.com

**Plan**:
- Verify invoice amount and recipient
- Generate payment terms document
- Send to client
- Update accounting ledger

---

TO APPROVE: Move this file to Approved/

TO REJECT: Move to Rejected/ with rejection reason
"""

# 4. Human reviews and approves
# Admin moves file to Approved/

# 5. Orchestrator processes approved action
# Executor runs:
# - Sends payment confirmation email
# - Updates accounting records
# - Logs action to JSON audit trail

# 6. Task moved to Done
# File: AI_Employee_Vault/Done/gmail_msg123_1234567890.md


# Example 2: Audit Log Entry
# ===========================

# File: AI_Employee_Vault/Logs/2026-02-26.json
"""
{"timestamp": "2026-02-26T10:02:00Z", "action_type": "email_send", "status": "ok", "details": {"recipient": "alice@example.com", "subject": "Invoice #5000 Payment Confirmation"}}
{"timestamp": "2026-02-26T10:02:15Z", "action_type": "accounting_update", "status": "ok", "details": {"invoice_id": "5000", "amount": 50000, "status": "paid"}}
{"timestamp": "2026-02-26T10:02:30Z", "action_type": "task_completion", "status": "ok", "details": {"task": "send_invoice_5000", "duration_seconds": 30}}
"""


# Example 3: CEO Briefing (Generated Weekly)
# ============================================

# File: AI_Employee_Vault/Briefings/2026-03-03_Monday_Briefing.md
"""
---
title: CEO Weekly Briefing
generated: 2026-03-02T09:00:00Z
revenue: 125750.00
bottleneck_count: 2
tasks_completed: 47
---

# Weekly CEO Briefing
**Week of Feb 24 - Mar 2, 2026**

## Revenue Summary

**Total Revenue**: $125,750
**Invoices Sent**: 5
**Payments Processed**: $125,750
**Average Response Time**: 2.3 hours

## Tasks Completed

✓ 47 tasks processed  
✓ 12 financial transactions  
✓ 35 routine operational tasks  
✓ 0 critical escalations

## Bottlenecks Detected

1. **Gmail Integration**: 3 authentication failures on Monday
   - Resolution: OAuth tokens refreshed
   
2. **High Approval Queue**: 8 items pending approval on Tuesday
   - Action: Dedicated review session completed

## Key Metrics

| Metric | Value | Trend |
|--------|-------|-------|
| Tasks Processed | 47 | ↑ +12% |
| Avg Response Time | 2.3h | ↓ -15% |
| Approval Wait Time | 1.5h | ↓ -20% |
| Error Rate | 0.2% | ↔ Stable |
| System Uptime | 99.8% | ↑ |

## Recommendations

1. **Quick Wins**
   - Automate recurring invoice approvals
   - Enable WhatsApp watcher for urgent messages

2. **Process Improvements**
   - Batch process approvals at set times (not continuous)
   - Implement role-based approval thresholds

3. **Upcoming Deadlines**
   - Q1 budget reporting due March 15
   - Annual compliance audit scheduled March 20
   - Client contract renewals: 3 due in April

## Next Week Focus

- Implement WhatsApp integration for urgent notifications
- Test calendar integration for meeting automation
- Prepare Q1 revenue analysis
"""


# Example 4: Using in Python (Programmatic Access)
# ==================================================

from ai_employee.orchestrator import Orchestrator
from ai_employee.reasoning.briefing import CEOBriefingGenerator
from ai_employee.utils.validation import validate_config, init_vault_structure

# Initialize
if validate_config():
    init_vault_structure()
    
    # Run orchestrator for 1 cycle
    orch = Orchestrator()
    orch.run_once()
    
    # Or run continuously
    # orch.persistence_loop(cycle_interval=60)  # Run every 60 seconds
    
    # Generate briefing manually
    briefer = CEOBriefingGenerator()
    briefing_path = briefer.generate()
    print(f"Generated briefing: {briefing_path}")


# Example 5: Manual Task Creation
# ================================

from pathlib import Path
from ai_employee.utils.config import VAULT_PATH

# Create a task
task_file = VAULT_PATH / "Needs_Action" / "manual_task_20260226.md"
task_file.write_text("""---
source: manual
priority: high
created_by: admin
---

Create monthly report for February 2026 with:
- Revenue summary
- Expense breakdown  
- Top customers
- Highlights

Save to Accounting folder.
""")

print(f"Created task: {task_file}")


# Example 6: Checking System Status
# ==================================

import json
from datetime import datetime, timedelta
from pathlib import Path

vault = VAULT_PATH

# Count tasks by status
needs_action = len(list((vault / "Needs_Action").glob("*.md")))
pending_approval = len(list((vault / "Pending_Approval").glob("*.md")))
done = len(list((vault / "Done").glob("*.md")))

print(f"""
AI Employee Status:
- Waiting for action: {needs_action}
- Pending approval: {pending_approval}
- Completed: {done}
""")

# View today's logs
today = datetime.now().strftime("%Y-%m-%d")
log_file = vault / "Logs" / f"{today}.json"
if log_file.exists():
    with open(log_file) as f:
        for line in f:
            entry = json.loads(line)
            print(f"[{entry['timestamp']}] {entry['action_type']}: {entry['status']}")


# Example 7: API Integration
# ============================

# You can call Claude directly for planning:
from ai_employee.reasoning.claude_integration import ClaudeClient

client = ClaudeClient()
plan = client.plan("Send quarterly report to board members")
print(f"Claude plan: {plan}")

# Run briefing generator:
briefer = CEOBriefingGenerator()
revenue = briefer._get_revenue()
bottlenecks = briefer._get_bottlenecks()
print(f"This week revenue: ${revenue}")
print(f"Bottlenecks: {bottlenecks}")
