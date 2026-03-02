# Security Model

This document explains the security architecture and best practices.

## Principles

1. **Local-First**: All sensitive data encrypted at rest, kept local
2. **No Secrets in Vault**: Credentials never stored in markdown files
3. **Human-in-the-Loop**: Approval workflow for sensitive actions
4. **Audit Trail**: Every action logged to immutable JSON
5. **Fail Secure**: Errors default to safe behavior

## Credential Management

### Storage

**✗ Never store in vault:**
```markdown
---
api_key: sk-1234567890
password: mysecretpassword
---
```

**✓ Always use environment variables:**
```bash
export CLAUDE_API_KEY=sk-1234567890
export GMAIL_CREDENTIALS=/path/to/credentials.json
```

### .env File

```bash
# .env (add to .gitignore!)
CLAUDE_API_KEY=sk-...
GMAIL_CREDENTIALS=~/.config/ai-employee/credentials.json
WHATSAPP_CREDENTIALS=~/.config/ai-employee/whatsapp-session
DRY_RUN=false
```

### Secure Storage (Production)

**Linux - Secrets Manager:**
```bash
# Store in system keyring
secret-tool store --label ai-employee-claude api_key sk-...

# In code:
import subprocess
key = subprocess.check_output(['secret-tool', 'lookup', 'api_key']).decode().strip()
```

**macOS - Keychain:**
```bash
# Store password
security add-generic-password -a ai-employee -s claude-api -w sk-...

# Retrieve
security find-generic-password -a ai-employee -s claude-api -w
```

**Docker - Secrets:**
```yaml
services:
  ai-employee:
    secrets:
      - claude_key
secrets:
  claude_key:
    file: ./secrets/claude.txt
```

## Action Classification

Actions are classified by sensitivity:

### Tier 1 (Auto-Execute, No Approval Needed)
- Reading emails/messages
- Creating task files
- Generating plans
- Dashboard updates

### Tier 2 (Requires Approval)
- **Financial**: Sending payment confirmations, invoices
- **Communication**: Sending external emails, messages
- **Access**: Creating/modifying user accounts
- **Data**: Large file operations, exports
- **Integrations**: Calling third-party APIs

### Tier 3 (Manual Only - Requires Special Permission)
- Deleting important records
- Modifying permissions
- Disabling services
- Data exports to external systems

## Approval Workflow

```
SENSITIVE ACTION DETECTED
    ↓
Planner flags with sensitive: true
    ↓
Create approval file in Pending_Approval/
    ↓
File contains:
  - What action will be taken
  - Who initiates (AI) and why
  - Who approved and when
    ↓
HUMAN REVIEW (must approve explicitly)
    ↓
Administrator moves file to Approved/
    ↓
ActionExecutor processes
    ↓
Logged to audit trail with:
  - Timestamp
  - Who approved
  - Action taken
  - Result (success/failure)
```

### Example Approval Request

```yaml
---
title: Send payment confirmation to alice@example.com
status: pending
sensitive: true
created: 2026-02-26T10:01:00Z
action_type: email_send
details:
  recipient: alice@example.com
  subject: Invoice INV-123 Paid
  amount: $5000
estimated_risk: medium
requires_approval: true
approved_by: null
approved_at: null
---

**Action**: Send email payment confirmation

**Recipient**: alice@example.com

**Amount**: $5,000 USD

**Reason**: Invoice INV-123 marked as paid in accounting system

**Initiated By**: AI Employee (autonomous system)

---

TO APPROVE: Move this file to Approved/ folder

TO REJECT: Move this file to Rejected/ folder with reason
```

## Rate Limiting

### Per-Minute Limit
```python
RATE_LIMIT_PER_MIN = 60  # Default: 1 action/second

# Enforced at:
# - API calls to Claude
# - Gmail API queries
# - MCP server calls
```

### Backoff Strategy
```python
@retry(
    max_attempts=3,
    initial_delay=1.0,
    backoff_factor=2.0  # 1s, 2s, 4s
)
```

Prevents thundering herd and respects API quotas.

## Audit Logging

### Log Format (JSON Lines)

Each action logged to `Logs/YYYY-MM-DD.json`:

```json
{"timestamp": "2026-02-26T10:02:00Z", "action_type": "email_send", "status": "ok", "details": {"recipient": "alice@example.com", "subject": "Invoice"}}
{"timestamp": "2026-02-26T10:03:15Z", "action_type": "email_send", "status": "error", "error": "SMTP timeout", "details": {"recipient": "bob@example.com"}}
{"timestamp": "2026-02-26T10:04:30Z", "action_type": "workflow_completed", "status": "ok", "details": {"task": "send_invoice_batch", "count": 3, "failures": 1}}
```

### Log Retention

- Keep minimum 90 days
- Archive older logs to compressed backup
- Never delete logs (immutable audit trail)

### Log Analysis

```bash
# Find all failed actions
grep '"status": "error"' Logs/*.json

# Count actions by type
grep -o '"action_type": "[^"]*"' Logs/*.json | sort | uniq -c

# Find email sends to specific recipient
grep 'alice@example.com' Logs/*.json
```

## Data Classification

### Public (in vault, no encryption)
- Task descriptions
- Plan outlines
- Completed tasks
- Dashboard status

### Sensitive (encrypted if exported)
- Email content (from Gmail watcher)
- Calendar details
- Chat messages (from WhatsApp watcher)

### Secret (never in vault)
- API keys
- Passwords
- OAuth tokens
- Database credentials

## Network Security

### Gmail API
- Uses OAuth 2.0 (not password)
- Requests only `gmail.readonly` scope
- Token refreshed automatically
- Token stored locally in `token.json` (add to `.gitignore`!)

### MCP Servers
- Communication over localhost:xxxx (not exposed)
- SSH tunneling for remote deployment
- TLS encryption in transit (production)

### External Integrations
- Rate limiting to prevent abuse
- Timeouts on all external calls
- Retry only on transient errors (5xx, timeout)
- Never retry on auth errors (4xx)

## DRY_RUN Mode

For testing without side effects:

```bash
export DRY_RUN=true
python -m ai_employee.orchestrator
```

Effects:
- No emails sent
- No files modified
- No calendar events created
- No third-party integrations called
- Still logs as if action succeeded (for testing logging)

Safe for:
- Testing approval workflows
- Verifying Claude planning
- Load testing orchestrator
- Developing new actions

## Best Practices

### For Administrators

1. **Rotate Credentials Regularly**
   ```bash
   # Every 90 days
   python setup.sh  # Re-authenticate Gmail
   # Update CLAUDE_API_KEY if needed
   ```

2. **Review Approval Queue**
   - Check `Pending_Approval/` daily
   - Don't approve unknown actions
   - Verify recipient/amount before payment approvals

3. **Monitor Logs**
   ```bash
   # Daily
   tail -f AI_Employee_Vault/Logs/$(date +%Y-%m-%d).json
   
   # Look for errors
   grep "error" Logs/$(date +%Y-%m-%d).json
   ```

4. **Backup Vault**
   ```bash
   # Weekly
   tar czf backup-vault-$(date +%Y-%m-%d).tar.gz AI_Employee_Vault/
   
   # Store offsite
   scp backup-vault-*.tar.gz remote-backup:/backups/
   ```

### For Developers

1. **Never Hardcode Secrets**
   ```python
   # ✗ Bad
   api_key = "sk-1234567890"
   
   # ✓ Good
   api_key = os.getenv("CLAUDE_API_KEY")
   if not api_key:
       raise ValueError("CLAUDE_API_KEY not set")
   ```

2. **Always Log User Actions**
   ```python
   logger.info("User %s approved action %s", user, action_id)
   ```

3. **Test with DRY_RUN**
   ```bash
   DRY_RUN=true pytest ai_employee/tests/
   ```

4. **Validate Input**
   ```python
   # Email validation
   import email_validator
   email_validator.validate_email(recipient)
   ```

## Incident Response

### If Credentials Leaked

1. **Immediately rotate:**
   - Regenerate Claude API key
   - Re-authenticate Gmail (revoke all tokens)
   - Update .env

2. **Inspect logs:**
   - Check what actions were taken with compromised key
   - Undo any unauthorized actions
   - Notify affected parties

3. **Document:**
   - Record incident timestamp
   - Description of compromise
   - Actions taken
   - Prevention for future

### If Vault Corrupted

1. **Assess damage:**
   - Check backup timestamps
   - Determine when corruption occurred
   - Identify affected tasks

2. **Restore:**
   ```bash
   # From backup
   tar xzf backup-vault-2026-02-20.tar.gz
   ```

3. **Retry failed tasks:**
   - Move corrupted files from Done/ back to Needs_Action/
   - Re-process with fresh Claude planning

## Compliance

### SOC 2 Readiness

- ✓ Audit logging of all actions
- ✓ Access control via approval workflow
- ✓ Encryption at rest (use system keyring)
- ✓ Incident response procedures
- ✓ Regular backups
- ✓ DRY_RUN mode for testing

### GDPR Considerations

If processing personal data:
- Right to access: All data in vault
- Right to delete: Remove from vault and logs (redact with PII removal tool)
- Consent: Document user consent to automation
- DPA: May need Data Processing Agreement with Anthropic

### Industry-Specific

**Healthcare (HIPAA)**
- Encrypt vault at rest: `cryptsetup`
- Audit trail: ✓ (logs all access)
- PHI retention: Follow HIPAA schedule

**Finance (PCI-DSS)**
- Never store payment card data
- Redact in logs: Use field masking
- Approved actions: Require dual approval

## Future Enhancements

- [ ] Role-based access control (RBAC)
- [ ] Multi-factor approval for high-risk actions
- [ ] End-to-end encryption for vault
- [ ] Integration with SIEM systems
- [ ] Automated PII redaction in logs
- [ ] Compliance reporting dashboard
