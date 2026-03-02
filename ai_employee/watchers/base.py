"""Base class for all watcher implementations."""

import abc
import logging
import os
from pathlib import Path
from typing import Optional

from ..utils.retry import retry
from ..utils.config import DRY_RUN, VAULT_PATH

logger = logging.getLogger(__name__)


class BaseWatcher(abc.ABC):
    """Abstract watcher that monitors a source and writes markdown to the vault.

    Derived classes must implement :py:meth:`poll` or similar.
    """

    def __init__(self, name: str):
        self.name = name
        self.output_dir = VAULT_PATH / "Needs_Action"
        os.makedirs(self.output_dir, exist_ok=True)

    @retry()
    def start(self):
        """Entry point for external orchestrator.

        Will run in loop or invoked periodically via cron.
        """
        logger.info("Starting watcher %s", self.name)
        try:
            self.poll()
        except Exception:
            logger.exception("Watcher %s encountered error", self.name)
            raise

    @abc.abstractmethod
    def poll(self):
        """Perform a single polling cycle, creating markdown files where needed."""
        raise NotImplementedError

    def write_markdown(self, filename: str, content: str):
        """Helper to write a markdown file in Needs_Action with YAML frontmatter."""
        if DRY_RUN:
            logger.info("DRY_RUN mode: would write %s", filename)
            return
        path = self.output_dir / filename
        with open(path, "w") as f:
            f.write(content)
        logger.info("Created action file %s", path)
