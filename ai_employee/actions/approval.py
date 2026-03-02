"""Approval workflow helpers: create, monitor, consume approvals."""

import logging
from pathlib import Path
from ..utils import config

logger = logging.getLogger(__name__)


class Approvals:
    def __init__(self):
        self.pending = config.VAULT_PATH / "Pending_Approval"
        self.approved = config.VAULT_PATH / "Approved"
        self.rejected = config.VAULT_PATH / "Rejected"
        for d in (self.pending, self.approved, self.rejected):
            d.mkdir(exist_ok=True)

    def request(self, name: str, details: str):
        path = self.pending / name
        if config.DRY_RUN:
            logger.info("DRY_RUN would request approval %s", name)
            return path
        with open(path, "w") as f:
            f.write(f"---\nstatus: pending\ndetails: |\n  {details}\n---\n")
        logger.info("Created approval file %s", path)
        return path

    def consume(self):
        """Return list of approved tasks and move them to done or actions."""
        results = []
        for path in self.approved.glob("*.md"):
            results.append(path)
        return results
