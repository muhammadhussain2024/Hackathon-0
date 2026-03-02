"""CEO Briefing generator that runs weekly."""

import logging
import json
from pathlib import Path
from datetime import datetime, timedelta

from ..utils.config import VAULT_PATH
from .claude_integration import ClaudeClient

logger = logging.getLogger(__name__)


class CEOBriefingGenerator:
    def __init__(self, claude: ClaudeClient = None):
        self.claude = claude or ClaudeClient()
        self.vault = VAULT_PATH
        self.done_dir = self.vault / "Done"
        self.briefing_dir = self.vault / "Briefings"
        self.accounting_dir = self.vault / "Accounting"
        self.briefing_dir.mkdir(exist_ok=True)

    def generate(self) -> str:
        """Generate CEO briefing for the week and save to Briefings folder."""
        logger.info("Generating CEO briefing")
        
        # Collect metrics
        revenue = self._get_revenue()
        bottlenecks = self._get_bottlenecks()
        done_tasks = self._get_done_tasks()
        
        # Use Claude to generate briefing
        briefing_text = self.claude.analyze_briefing(revenue, bottlenecks, done_tasks)
        
        # Generate filename (next Monday's date)
        today = datetime.now()
        days_until_monday = (7 - today.weekday()) % 7
        if days_until_monday == 0:
            days_until_monday = 7
        next_monday = today + timedelta(days=days_until_monday)
        
        filename = f"{next_monday.strftime('%Y-%m-%d')}_Monday_Briefing.md"
        filepath = self.briefing_dir / filename
        
        # Write briefing with frontmatter
        full_content = f"""---
title: CEO Weekly Briefing
generated: {datetime.now().isoformat()}
revenue: {revenue}
bottleneck_count: {len(bottlenecks)}
tasks_completed: {len(done_tasks)}
---

{briefing_text}
"""
        with open(filepath, "w") as f:
            f.write(full_content)
        
        logger.info("CEO briefing saved to %s", filepath)
        return str(filepath)

    def _get_revenue(self) -> float:
        """Extract revenue from accounting folder."""
        total = 0.0
        if self.accounting_dir.exists():
            for path in self.accounting_dir.glob("*.json"):
                try:
                    with open(path) as f:
                        data = json.load(f)
                        if "revenue" in data:
                            total += float(data["revenue"])
                except Exception as exc:
                    logger.warning("Failed to parse %s: %s", path, exc)
        return total

    def _get_bottlenecks(self) -> list:
        """Analyze dashboard and logs for bottlenecks."""
        bottlenecks = []
        dashboard_path = self.vault / "Dashboard.md"
        if dashboard_path.exists():
            content = dashboard_path.read_text()
            if "bottleneck" in content.lower() or "delay" in content.lower():
                bottlenecks.append("See Dashboard for details")
        return bottlenecks

    def _get_done_tasks(self) -> list:
        """Get list of recently completed tasks."""
        tasks = []
        if self.done_dir.exists():
            for path in sorted(self.done_dir.glob("*.md"))[-10:]:
                tasks.append(path.stem)
        return tasks
