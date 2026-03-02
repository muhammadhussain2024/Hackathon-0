"""Main orchestrator that ties perception, reasoning, and actions together."""

import logging
import time
import json
from pathlib import Path
from datetime import datetime, timedelta
import schedule

from .reasoning.planner import Planner
from .reasoning.briefing import CEOBriefingGenerator
from .actions.approval import Approvals
from .actions.executor import ActionExecutor
from .utils.logging import setup_logging
from .utils import config

logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self):
        setup_logging()
        self.planner = Planner()
        self.approvals = Approvals()
        self.executor = ActionExecutor()
        self.briefer = CEOBriefingGenerator()
        self.needs_dir = config.VAULT_PATH / "Needs_Action"
        self.approved_dir = config.VAULT_PATH / "Approved"
        self.done_dir = config.VAULT_PATH / "Done"
        self.dashboard = config.VAULT_PATH / "Dashboard.md"
        
        # Schedule weekly briefing for Sunday at 9 AM
        schedule.every().sunday.at("09:00").do(self._generate_briefing)

    def run_once(self):
        """Execute one orchestration cycle."""
        logger.info("Orchestrator cycle start")
        
        try:
            # 1. Process new needs
            self.planner.process_all()
            
            # 2. Handle any newly approved items
            self._consume_approvals()
            
            # 3. Update dashboard
            self._update_dashboard()
            
        except Exception as exc:
            logger.exception("Orchestration cycle failed: %s", exc)
        
        logger.info("Orchestrator cycle complete")

    def _consume_approvals(self):
        """Process approved tasks and execute actions."""
        approved_items = self.approvals.consume()
        for path in approved_items:
            logger.info("Processing approved item: %s", path.name)
            
            try:
                # parse content
                content = path.read_text()
                # Extract action details from YAML frontmatter if needed
                
                # For now, simple move to done
                dest = self.done_dir / path.name
                if not config.DRY_RUN:
                    path.replace(dest)
                logger.info("Moved approved item %s to done", path.name)
                
            except Exception as exc:
                logger.error("Failed to consume approval %s: %s", path, exc)

    def _update_dashboard(self):
        """Update dashboard with current status."""
        if not config.DRY_RUN and self.dashboard.exists():
            needs_count = len(list(self.needs_dir.glob("*.md")))
            pending_count = len(list(self.approvals.pending.glob("*.md")))
            done_count = len(list(self.done_dir.glob("*.md")))
            
            content = f"""---
title: Dashboard
last_updated: {datetime.now().isoformat()}
---

# AI Employee Dashboard

## Status

- **Active**: Yes
- **Last update**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Metrics

- Tasks in Needs_Action: {needs_count}
- Pending approvals: {pending_count}
- Completed tasks: {done_count}

## Watchers

- Gmail: Running
- WhatsApp: Running
- FileSystem: Running
"""
            with open(self.dashboard, "w") as f:
                f.write(content)
            logger.info("Dashboard updated")

    def _generate_briefing(self):
        """Generate CEO briefing (called weekly)."""
        logger.info("Generating CEO briefing")
        try:
            self.briefer.generate()
        except Exception as exc:
            logger.error("Failed to generate briefing: %s", exc)

    def persistence_loop(self, max_iters: int = None, cycle_interval: int = 30):
        """Ralph-style loop: keep working until tasks done or tag returned.
        
        Args:
            max_iters: Max iterations before stopping (None for infinite)
            cycle_interval: Seconds between cycles
        """
        iters = 0
        logger.info("Starting persistence loop (max_iters=%s)", max_iters or "unlimited")
        
        try:
            while max_iters is None or iters < max_iters:
                # Check if it's time to run scheduled tasks
                schedule.run_pending()
                
                # Run main cycle
                self.run_once()
                
                iters += 1
                time.sleep(cycle_interval)
        
        except KeyboardInterrupt:
            logger.info("Persistence loop interrupted")
        except Exception as exc:
            logger.exception("Persistence loop failed: %s", exc)
        finally:
            logger.info("Persistence loop ended after %d iterations", iters)


if __name__ == "__main__":
    # delegate to package entry point
    from . import __main__
    from .utils.logging import setup_logging

    setup_logging()
    __main__.main()