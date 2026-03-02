"""Watcher supervisor: restart failed watchers and maintain PIDs."""

import logging
import subprocess
import time
import signal
from pathlib import Path
from typing import Dict

from .utils.logging import setup_logging
from .utils.config import VAULT_PATH

logger = logging.getLogger(__name__)

WATCHER_SCRIPTS = [
    "ai_employee/watchers/gmail.py",
    "ai_employee/watchers/whatsapp.py",
]

PID_FILE = VAULT_PATH / "watchdog.pid"


def start_watcher(script: str) -> subprocess.Popen:
    """Start a watcher process."""
    logger.info("Starting watcher script %s", script)
    return subprocess.Popen(
        ["python", "-u", script],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def monitor(restart_interval: int = 10, check_interval: int = 5):
    """Monitor watcher processes and restart if crashed.
    
    Args:
        restart_interval: Minimum seconds before restarting a failed watcher
        check_interval: Seconds between status checks
    """
    setup_logging()
    
    # Write PID file
    with open(PID_FILE, "w") as f:
        f.write(str(subprocess.os.getpid()))
    
    procs: Dict[str, tuple] = {}  # script -> (popen, last_restart_time)
    
    logger.info("Watchdog started, monitoring %d watchers", len(WATCHER_SCRIPTS))
    
    def graceful_shutdown(signum, frame):
        logger.info("Watchdog shutting down gracefully")
        for script, (proc, _) in procs.items():
            if proc and proc.poll() is None:
                logger.info("Terminating watcher %s (PID %d)", script, proc.pid)
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
        PID_FILE.unlink(missing_ok=True)
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, graceful_shutdown)
    signal.signal(signal.SIGINT, graceful_shutdown)
    
    try:
        # Start all watchers
        for script in WATCHER_SCRIPTS:
            procs[script] = (start_watcher(script), time.time())
        
        while True:
            time.sleep(check_interval)
            now = time.time()
            
            for script in WATCHER_SCRIPTS:
                proc, last_restart = procs[script]
                
                if proc.poll() is not None:
                    # Process exited
                    if now - last_restart > restart_interval:
                        logger.warning("Watcher %s exited, restarting", script)
                        procs[script] = (start_watcher(script), now)
                    else:
                        logger.warning("Watcher %s exited too soon, waiting before restart", script)
    
    except KeyboardInterrupt:
        logger.info("Watchdog terminated")
    finally:
        PID_FILE.unlink(missing_ok=True)


if __name__ == "__main__":
    monitor()
