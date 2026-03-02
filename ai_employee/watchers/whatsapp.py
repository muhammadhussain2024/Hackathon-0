"""WhatsApp watcher using Playwright to scrape unread chats."""

import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import hashlib

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    pass

from .base import BaseWatcher
from ..utils.retry import retry
from ..utils.config import DRY_RUN

logger = logging.getLogger(__name__)

KEYWORDS = ["invoice", "urgent", "payment", "help", "import", "export", "sync"]


class WhatsAppWatcher(BaseWatcher):
    """Monitor WhatsApp Web for important messages."""

    def __init__(self, headless: bool = True):
        super().__init__(name="whatsapp")
        self.processed_ids = set()
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None

    @retry(max_attempts=2, initial_delay=5.0)
    def poll(self):
        """Poll WhatsApp Web for unread important messages."""
        logger.info("Starting WhatsApp browser session (headless=%s)", self.headless)
        
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=self.headless)
                context = browser.new_context()
                page = context.new_page()
                
                # Navigate to WhatsApp Web
                page.goto("https://web.whatsapp.com", timeout=30000)
                
                # Wait for login indicator
                try:
                    page.wait_for_selector('[data-testid="conversation-panel"]', timeout=10000)
                except PlaywrightTimeout:
                    logger.warning("WhatsApp login might be required - please scan QR code")
                    # In headless mode without existing session, this will timeout
                    # Manual intervention required
                    browser.close()
                    return
                
                # Find unread chats
                self._process_unread_chats(page)
                
                browser.close()
        except Exception as exc:
            logger.error("WhatsApp polling error: %s", exc)
            raise

    def _process_unread_chats(self, page):
        """Process unread chats with keyword matching."""
        try:
            # Find all conversation items
            chat_elements = page.query_selector_all('[data-testid="chat-list-item"]')
            logger.info("Found %d chat items", len(chat_elements))
            
            for chat_elem in chat_elements:
                try:
                    # Check if unread (has unread badge)
                    unread_badge = chat_elem.query_selector('[data-testid="unread-badge"]')
                    if not unread_badge:
                        continue
                    
                    # Get chat title and preview
                    title_elem = chat_elem.query_selector('[title]')
                    title = title_elem.get_attribute('title') if title_elem else "Unknown"
                    
                    # Get message preview
                    msg_preview_elem = chat_elem.query_selector('.\\!truncate')
                    msg_preview = msg_preview_elem.text_content() if msg_preview_elem else ""
                    
                    # Check keywords
                    text_to_check = f"{title} {msg_preview}".lower()
                    if not any(k in text_to_check for k in KEYWORDS):
                        continue
                    
                    # Generate unique ID for deduplication
                    chat_id = hashlib.sha256(title.encode()).hexdigest()[:12]
                    if chat_id in self.processed_ids:
                        continue
                    
                    self.processed_ids.add(chat_id)
                    
                    # Create markdown file
                    filename = f"whatsapp_{chat_id}_{int(datetime.now().timestamp())}.md"
                    content = f"""---
source: whatsapp
chat_id: {chat_id}
title: {title}
timestamp: {datetime.now().isoformat()}
---

**Chat**: {title}

**Message**: {msg_preview}
"""
                    if not DRY_RUN:
                        self.write_markdown(filename, content)
                    else:
                        logger.info("DRY_RUN: would write WhatsApp message from %s", title)
                
                except Exception as exc:
                    logger.warning("Failed to process chat element: %s", exc)
                    continue
        
        except Exception as exc:
            logger.error("Error processing unread chats: %s", exc)
            raise
