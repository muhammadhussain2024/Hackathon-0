"""Package entry point for running the AI Employee.

Supports normal operation and a `--test` flag to exercise a complete
workflow without requiring external credentials.
"""

import argparse
import logging
import subprocess
import threading
import time
from pathlib import Path

from .orchestrator import Orchestrator
from .utils.validation import validate_config, init_vault_structure
from .utils import config

logger = logging.getLogger(__name__)


def start_watchers(interval: int = 60):
    """Spin up watcher loops in separate threads."""
    from .watchers.gmail import GmailWatcher
    from .watchers.whatsapp import WhatsAppWatcher
    from .watchers.fs_watcher import FileSystemWatcher

    watchers = [GmailWatcher(), WhatsAppWatcher(), FileSystemWatcher()]

    def loop(w):
        while True:
            try:
                w.poll()
            except Exception as e:
                logger.error("Watcher %s error: %s", w.name, e)
            time.sleep(interval)

    for w in watchers:
        t = threading.Thread(target=loop, args=(w,), daemon=True)
        t.start()
        logger.info("Started watcher thread for %s", w.name)


def run_test_mode():
    """Create a fake task and run one cycle to verify functionality."""
    needs = config.VAULT_PATH / "Needs_Action"
    needs.mkdir(parents=True, exist_ok=True)
    testfile = needs / "test_task.md"
    testfile.write_text("""---
source: test
priority: low
---

This is a synthetic task for test mode.
""")
    logger.info("Created test task %s", testfile)
    orch = Orchestrator()
    orch.run_once()
    if (VAULT_PATH / "Done" / "test_task.md").exists():
        logger.info("Test task processed successfully")
    else:
        logger.error("Test task was not processed")


def main():
    parser = argparse.ArgumentParser(description="AI Employee orchestration")
    parser.add_argument("--test", action="store_true", help="run a single test cycle")
    args = parser.parse_args()

    # initialize and validate
    init_vault_structure()
    validate_config(test_mode=args.test)

    # if running a single test cycle, mark test mode and allow full actions
    if args.test:
        config.TEST_MODE = True
        # disable dry-run so the cycle moves files into Done
        config.DRY_RUN = False

    # start watchers unless in test mode
    if not args.test:
        start_watchers()

    if args.test:
        logger.info("Running in test mode")
        run_test_mode()
        return

    # normal operation
    orch = Orchestrator()
    orch.persistence_loop()


if __name__ == "__main__":
    setup_logging = __import__('ai_employee.utils.logging', fromlist=['setup_logging']).setup_logging
    setup_logging()
    main()
