"""File system watcher watching a drop folder for new files."""

import logging
import shutil
from pathlib import Path

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from .base import BaseWatcher
from ..utils.retry import retry

logger = logging.getLogger(__name__)

DROP_FOLDER = Path("/tmp/ai_drop")  # configurable via env in future


class _DropHandler(FileSystemEventHandler):
    def __init__(self, watcher: "FileSystemWatcher"):
        self.watcher = watcher

    def on_created(self, event):
        if event.is_directory:
            return
        self.watcher.handle_new_file(Path(event.src_path))


class FileSystemWatcher(BaseWatcher):
    def __init__(self):
        super().__init__(name="filesystem")
        self.observer: Observer = Observer()

    @retry()
    def poll(self):
        logger.debug("Starting file system observer on %s", DROP_FOLDER)
        event_handler = _DropHandler(self)
        self.observer.schedule(event_handler, str(DROP_FOLDER), recursive=False)
        self.observer.start()
        # in a real implementation, this would run forever or in a thread
        # here we simply start and immediately stop for example purposes
        self.observer.stop()
        self.observer.join()

    def handle_new_file(self, path: Path):
        logger.info("Detected new file %s", path)
        dest = self.output_dir / path.name
        if not DRY_RUN:
            shutil.copy2(path, dest)
            logger.info("Copied %s to %s", path, dest)
        markdown = f"""---
source: filesystem
original_path: {path}
filename: {path.name}
---

File was dropped into watch folder.
"""
        self.write_markdown(f"fs_{path.name}.md", markdown)
