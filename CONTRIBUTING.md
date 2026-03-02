# Contributing to AI Employee

Thank you for your interest in contributing! This guide explains how to extend and customize the system.

## Architecture Overview

The system is organized into 5 layers:

1. **Knowledge Layer** - Obsidian-style markdown vault
2. **Perception Layer** - Watchers that detect events
3. **Reasoning Layer** - Claude integration for planning
4. **Action Layer** - Execution and approvals
5. **Orchestration Layer** - Coordination and persistence

## Adding a New Watcher

To monitor a new data source (Slack, Jira, etc.):

### 1. Create Watcher Class

```python
# ai_employee/watchers/slack_watcher.py
from .base import BaseWatcher
from ..utils.retry import retry

class SlackWatcher(BaseWatcher):
    def __init__(self):
        super().__init__(name="slack")
        # Initialize API client
    
    @retry(max_attempts=3)
    def poll(self):
        """Check for new important messages."""
        # Get messages from Slack
        for message in get_important_messages():
            # Create markdown file
            content = f"""---
source: slack
channel: {message.channel}
---

{message.text}
"""
            self.write_markdown(f"slack_{message.id}.md", content)
```

### 2. Register in Watchdog

```python
# ai_employee/watchdog.py
WATCHER_SCRIPTS = [
    "ai_employee/watchers/gmail.py",
    "ai_employee/watchers/slack_watcher.py",  # ADD THIS
]
```

### 3. Configuration

Add to `.env`:
```bash
SLACK_BOT_TOKEN=xoxb-...
SLACK_KEYWORDS=urgent,help,invoice
```

## Adding a New Action

To support a new action type (SMS, Webhook, Database):

### 1. Add to ActionExecutor

```python
# ai_employee/actions/executor.py
def execute_sms_send(self, phone: str, message: str) -> bool:
    """Send SMS message."""
    logger.info("Sending SMS to %s", phone)
    
    if DRY_RUN:
        logger.info("DRY_RUN: would send SMS")
        self._log_action("sms_send", {"phone": phone}, "dry_run")
        return True
    
    try:
        # Call SMS API (Twilio, etc.)
        send_sms(phone, message)
        self._log_action("sms_send", {"phone": phone}, "ok")
        return True
    except Exception as exc:
        logger.error("SMS failed: %s", exc)
        self._log_action("sms_send", {"phone": phone}, "error", str(exc))
        return False
```

### 2. Update Planner (if sensitive)

```python
# ai_employee/reasoning/planner.py
SENSITIVE_ACTIONS = [
    'send_email',
    'send_sms',  # ADD THIS
    'send_payment',
]

# Mark action as sensitive in plan detection
if any(action in plan_text.lower() for action in SENSITIVE_ACTIONS):
    sensitive = True
```

## Adding New Reasoning Capability

To enhance Claude's planning abilities:

### 1. Add Method to ClaudeClient

```python
# ai_employee/reasoning/claude_integration.py
def generate_invoice(self, customer: str, amount: float, items: list) -> str:
    """Generate invoice using Claude."""
    prompt = f"""Generate professional invoice for:
    Customer: {customer}
    Amount: ${amount}
    Items: {items}
    
    Return as markdown suitable for emailing."""
    
    message = self.client.messages.create(
        model=self.model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text
```

### 2. Call from Planner

```python
# ai_employee/reasoning/planner.py
if "invoice" in content.lower():
    invoice_text = self.claude.generate_invoice(...)
    # Use generated invoice
```

## Testing

### Unit Tests

```bash
# Test specific module
pytest ai_employee/tests/test_retry.py -v

# Test with markers
pytest -m unit -v
pytest -m integration -v
```

### Integration Tests

```bash
# Run full workflow test
pytest ai_employee/tests/test_integration.py::test_full_workflow_simple_task -v
```

### Manual Testing

```bash
# Dry run (no changes)
DRY_RUN=true python -m ai_employee.orchestrator

# With debug logging
PYTHONLOGLEVEL=DEBUG python -m ai_employee.orchestrator
```

## Code Style

### Format with Black

```bash
pip install black
black ai_employee/
```

### Type Hints

Use type hints for clarity:

```python
from typing import Dict, List, Optional

def process(name: str, items: List[str]) -> Dict[str, int]:
    """Process items and return counts."""
    return {"count": len(items)}
```

### Documentation

Document all modules and functions:

```python
"""Module docstring explaining purpose."""

def my_function(arg1: str, arg2: int) -> bool:
    """
    Brief one-liner.
    
    Detailed explanation if needed.
    
    Args:
        arg1: Description of arg1
        arg2: Description of arg2
    
    Returns:
        Description of return value
    """
    pass
```

## Debugging

### View Logs

```bash
# Recent logs
journalctl --user -u ai-employee-orchestrator -n 100

# Follow live
journalctl --user -u ai-employee-orchestrator -f

# Search for errors
journalctl --user -u ai-employee-orchestrator | grep ERROR
```

### Check Vault

```bash
# List needs
ls AI_Employee_Vault/Needs_Action/

# Check pending approvals
cat AI_Employee_Vault/Pending_Approval/*.md

# View JSON logs
python -m json.tool AI_Employee_Vault/Logs/2026-02-26.json | less
```

### Debug Mode

```python
# In your code
import pdb; pdb.set_trace()

# Or use logging
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("Debug message: %s", variable)
```

## Security Considerations

When adding features:

1. **Never store secrets in vault** - Use environment variables only
2. **Validate all external input** - Don't trust email/message content
3. **Log sensitive actions** - Create audit trail for compliance
4. **Use DRY_RUN** - Test new features safely
5. **Add approval for risk** - Financial/security actions need approval

Example:

```python
# BAD - stores secret in vault
def bad_implementation():
    api_key = "sk-1234567890"  # ✗ NEVER
    return api_key

# GOOD - reads from environment
def good_implementation():
    api_key = os.getenv("MY_API_KEY")  # ✓ CORRECT
    if not api_key:
        raise ValueError("MY_API_KEY not configured")
    return api_key
```

## Performance Optimization

### Reduce Cycle Time

If watchers are slow:

```python
# Use more frequent cycling
orch.persistence_loop(cycle_interval=10)  # Instead of 30
```

### Batch Processing

For high volume:

```python
# Process multiple items in one cycle
def process_bulk(self, items: List[Path]) -> int:
    """Process multiple items and return count."""
    count = 0
    for item in items:
        self.process_file(item)
        count += 1
    return count
```

### Caching

Avoid repeated Claude calls:

```python
# Cache plans
self.plan_cache = {}

def get_plan(self, task_key: str, task_text: str):
    if task_key in self.plan_cache:
        return self.plan_cache[task_key]
    plan = self.claude.plan(task_text)
    self.plan_cache[task_key] = plan
    return plan
```

## Deployment

### Docker Image

Extend Dockerfile for custom needs:

```dockerfile
# Added dependencies
RUN apt-get install -y extra-dependency
RUN pip install custom-package
```

### systemd Service

Create custom service:

```ini
[Unit]
Description=My Custom AI Task
After=ai-employee-orchestrator.service

[Service]
ExecStart=/usr/bin/python3 -m ai_employee.custom_module
Restart=always
```

## Reporting Issues

Found a bug? Please include:

1. Steps to reproduce
2. Expected behavior
3. Actual behavior
4. Logs (sanitized)
5. Python version
6. Environment (Ubuntu/Docker/WSL)

## Submitting Changes

1. Fork the repository
2. Create feature branch: `git checkout -b feature/my-feature`
3. Make changes with tests
4. Run tests: `pytest`
5. Commit: `git commit -m "Add my feature"`
6. Push: `git push origin feature/my-feature`
7. Open Pull Request

## Questions?

- Check [ARCHITECTURE.md](ai_employee/docs/ARCHITECTURE.md) for design
- See [EXAMPLES.md](ai_employee/docs/EXAMPLES.md) for usage patterns
- Read [SECURITY.md](ai_employee/docs/SECURITY.md) for security guidelines

Happy contributing!
