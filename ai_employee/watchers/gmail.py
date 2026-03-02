"""Gmail watcher using Google API to monitor unread/important messages."""

import logging
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient import discovery
from googleapiclient.errors import HttpError

from .base import BaseWatcher
from ..utils.retry import retry
from ..utils.config import DRY_RUN

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


class GmailWatcher(BaseWatcher):
    """Poll Gmail for unread important emails and create action files."""

    def __init__(self, credentials_file: str = "credentials.json"):
        super().__init__(name="gmail")
        self.credentials_file = credentials_file
        self.processed_hashes = set()
        self.service = None

    def _authenticate(self) -> Optional[object]:
        """Authenticate to Gmail API."""
        try:
            creds = None
            token_file = Path("token.json")
            
            if token_file.exists():
                creds = Credentials.from_authorized_user_file(token_file, SCOPES)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                
                with open(token_file, "w") as token:
                    token.write(creds.to_json())
            
            return discovery.build("gmail", "v1", credentials=creds)
        except Exception as exc:
            logger.error("Gmail authentication failed: %s", exc)
            return None

    @retry(max_attempts=3, initial_delay=2.0)
    def poll(self):
        """Poll Gmail for unread important emails."""
        if not self.service:
            self.service = self._authenticate()
            if not self.service:
                return
        
        try:
            # query for unread and important/starred messages
            query = "is:unread OR is:starred"
            results = self.service.users().messages().list(userId="me", q=query, maxResults=10).execute()
            messages = results.get("messages", [])
            
            logger.info("Gmail: found %d unread/important messages", len(messages))
            
            for msg in messages:
                msg_id = msg["id"]
                msg_data = self.service.users().messages().get(userId="me", id=msg_id, format="full").execute()
                headers = msg_data["payload"].get("headers", [])
                
                subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No subject")
                sender = next((h["value"] for h in headers if h["name"] == "From"), "Unknown")
                date_str = next((h["value"] for h in headers if h["name"] == "Date"), "")
                
                # avoid reprocessing same message
                msg_hash = self._hash_message(msg_id, subject[:50])
                if msg_hash in self.processed_hashes:
                    continue
                
                self.processed_hashes.add(msg_hash)
                
                # get snippet
                snippet = msg_data.get("snippet", "")[:300]
                
                # create markdown file
                filename = f"gmail_{msg_id}_{int(datetime.now().timestamp())}.md"
                content = f"""---
source: gmail
message_id: {msg_id}
from: {sender}
subject: {subject}
received: {date_str}
---

{snippet}
"""
                if not DRY_RUN:
                    self.write_markdown(filename, content)
                else:
                    logger.info("DRY_RUN: would write %s", filename)
        
        except HttpError as exc:
            logger.error("Gmail API error: %s", exc)
            raise

    def _hash_message(self, message_id: str, snippet: str) -> str:
        return hashlib.sha256(f"{message_id}:{snippet}".encode()).hexdigest()
