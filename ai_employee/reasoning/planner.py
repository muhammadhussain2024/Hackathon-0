"""Logic for reading vault items and generating plans using Claude."""

import logging
from pathlib import Path
import os
import yaml

from ..utils import config
# use config.VAULT_PATH dynamically to allow tests to patch it
from .claude_integration import ClaudeClient

logger = logging.getLogger(__name__)


class Planner:
    def __init__(self, claude: ClaudeClient = None):
        self.claude = claude or ClaudeClient()
        self.needs_dir = config.VAULT_PATH / "Needs_Action"
        self.plans_dir = config.VAULT_PATH / "Plans"
        self.pending_dir = config.VAULT_PATH / "Pending_Approval"
        self.done_dir = config.VAULT_PATH / "Done"
        os.makedirs(self.plans_dir, exist_ok=True)
        os.makedirs(self.pending_dir, exist_ok=True)
        os.makedirs(self.done_dir, exist_ok=True)

    def process_all(self):
        """Process all files in Needs_Action."""
        for path in sorted(self.needs_dir.glob("*.md")):
            try:
                self.process_file(path)
            except Exception:
                logger.exception("Failed processing %s", path)

    def process_file(self, path: Path):
        logger.info("Processing need file %s", path)
        content = path.read_text()
        
        # call Claude to make plan (or simulate when dry-run/test)
        if config.TEST_MODE or config.DRY_RUN:
            logger.info("TEST/DRY run active: generating dummy plan for %s", path.name)
            plan = {
                "title": f"[TEST_MODE] {path.stem}",
                "plan": ["No real planning executed (test mode)"],
                "estimated_duration": "0",
                "sensitive": False,
            }
        else:
            try:
                plan = self.claude.plan(content)
            except Exception as exc:
                logger.error("Claude failed for %s: %s", path, exc)
                return
        
        yaml_data = {
            "title": plan.get("title", "Untitled"),
            "plan": plan.get("plan", []),
            "estimated_duration": plan.get("estimated_duration", "unknown"),
            "status": "pending",
        }
        sensitive = plan.get("sensitive", False)

        plan_filename = self.plans_dir / f"plan_{path.name}"
        with open(plan_filename, "w") as f:
            yaml.dump(yaml_data, f)
        logger.info("Wrote plan %s", plan_filename)

        if sensitive:
            # create approval file
            approval_path = self.pending_dir / path.name
            approval_data = {
                "title": yaml_data["title"],
                "status": "pending",
                "sensitive": True,
                "original_file": str(path),
            }
            with open(approval_path, "w") as f:
                yaml.dump(approval_data, f)
                f.write("\n---\n\n")
                f.write(content)
            
            if not config.DRY_RUN:
                logger.info("Created approval request %s", approval_path)
            else:
                logger.info("DRY_RUN: would create approval %s", approval_path)
        else:
            # move to done immediately for simple tasks
            if not config.DRY_RUN:
                dest = self.done_dir / path.name
                path.replace(dest)
                logger.info("Moved %s to done", path)
            else:
                logger.info("DRY_RUN: would move %s to done", path)
