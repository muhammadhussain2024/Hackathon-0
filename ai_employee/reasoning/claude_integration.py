"""Actual Claude Code integration using Anthropic API."""

import logging
import json
from typing import Dict, Any, Optional
import anthropic

from ..utils.config import CLAUDE_API_KEY

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Client for Claude AI using Anthropic SDK."""

    def __init__(self, api_key: Optional[str] = CLAUDE_API_KEY, model: str = "claude-3-5-sonnet-20241022"):
        if not api_key:
            raise ValueError("Claude API key not set in environment")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    def plan(self, input_text: str) -> Dict[str, Any]:
        """Send task description to Claude and get structured plan.
        
        Returns:
            Dict with 'plan' (list of steps), 'sensitive' (bool), 'title' (str)
        """
        prompt = f"""You are an autonomous AI employee planning system. You receive task descriptions
and must create structured action plans.

Analyze this task:

{input_text}

Respond in JSON format with:
{{
    "title": "Brief task title",
    "plan": ["step 1", "step 2", ...],
    "sensitive": false,
    "estimated_duration": "human-readable duration",
    "dependencies": [],
    "notes": "Optional notes"
}}

If the task involves financial, security, or personnel decisions, set "sensitive": true.
"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            response_text = message.content[0].text
            # parse JSON from response
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start >= 0 and end > start:
                plan_data = json.loads(response_text[start:end])
                logger.info("Claude plan generated: %s", plan_data.get("title"))
                return plan_data
            else:
                raise ValueError("No JSON found in Claude response")
        except anthropic.APIError as exc:
            logger.error("Claude API error: %s", exc)
            raise

    def analyze_briefing(self, revenue: float, bottlenecks: list, done_tasks: list) -> str:
        """Generate CEO briefing summary from weekly metrics."""
        prompt = f"""Generate a CEO briefing using this weekly data:

Revenue: ${revenue}
Bottlenecks: {json.dumps(bottlenecks)}
Completed tasks: {json.dumps(done_tasks)}

Write a concise, actionable briefing in markdown covering:
- Revenue summary
- Top bottlenecks (if any)
- Next week focus
- Quick wins
"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}],
            )
            briefing = message.content[0].text
            logger.info("CEO briefing generated (%d chars)", len(briefing))
            return briefing
        except anthropic.APIError as exc:
            logger.error("Claude API error during briefing: %s", exc)
            raise
