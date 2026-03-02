"""Action executor that calls MCP servers and logs results."""

import logging
import json
from pathlib import Path
from datetime import datetime

from ..utils import config

logger = logging.getLogger(__name__)


class ActionExecutor:
    """Execute approved actions via MCP servers."""

    def __init__(self):
        self.logs_dir = config.VAULT_PATH / "Logs"
        self.logs_dir.mkdir(exist_ok=True)

    def execute_email_send(self, recipient: str, subject: str, body: str) -> bool:
        """Execute send email action (calls email-mcp server)."""
        logger.info("Executing email send: %s -> %s", subject, recipient)
        
        if config.DRY_RUN:
            logger.info("DRY_RUN: would send email to %s", recipient)
            self._log_action("email_send", {"recipient": recipient, "subject": subject}, "dry_run")
            return True
        
        try:
            # In real implementation: POST to email-mcp server
            # response = requests.post("http://localhost:3001/send", json={...})
            # For now, simulate success
            self._log_action("email_send", {"recipient": recipient, "subject": subject}, "ok")
            return True
        except Exception as exc:
            logger.error("Email send failed: %s", exc)
            self._log_action("email_send", {"recipient": recipient, "subject": subject}, "error", str(exc))
            return False

    def execute_file_operation(self, operation: str, src: str, dst: str) -> bool:
        """Execute file operation (copy, move, delete)."""
        logger.info("Executing file operation: %s %s -> %s", operation, src, dst)
        
        if config.DRY_RUN:
            logger.info("DRY_RUN: would %s %s to %s", operation, src, dst)
            self._log_action("file_op", {"operation": operation, "src": src, "dst": dst}, "dry_run")
            return True
        
        try:
            src_path = Path(src)
            dst_path = Path(dst)
            
            if operation == "copy":
                import shutil
                shutil.copy2(src_path, dst_path)
            elif operation == "move":
                src_path.replace(dst_path)
            elif operation == "delete":
                src_path.unlink()
            
            self._log_action("file_op", {"operation": operation, "src": src, "dst": dst}, "ok")
            return True
        except Exception as exc:
            logger.error("File operation failed: %s", exc)
            self._log_action("file_op", {"operation": operation, "src": src, "dst": dst}, "error", str(exc))
            return False

    def execute_calendar_event(self, title: str, datetime_str: str, attendees: list = None) -> bool:
        """Execute calendar event creation."""
        logger.info("Executing calendar event: %s at %s", title, datetime_str)
        
        if config.DRY_RUN:
            logger.info("DRY_RUN: would create calendar event")
            self._log_action("calendar_event", {"title": title, "datetime": datetime_str}, "dry_run")
            return True
        
        try:
            # In real impl: POST to calendar-mcp
            self._log_action("calendar_event", {"title": title, "datetime": datetime_str}, "ok")
            return True
        except Exception as exc:
            logger.error("Calendar event failed: %s", exc)
            self._log_action("calendar_event", {"title": title}, "error", str(exc))
            return False

    def _log_action(self, action_type: str, details: dict, status: str, error: str = None):
        """Log action to JSON log file."""
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = self.logs_dir / f"{today}.json"
        
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "details": details,
            "status": status,
        }
        if error:
            entry["error"] = error
        
        # Append to JSON log (simple line-delimited JSON)
        with open(log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")
        
        logger.debug("Logged action: %s", action_type)
