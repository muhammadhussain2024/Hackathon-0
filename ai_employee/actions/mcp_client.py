"""Client wrappers for interacting with MCP servers."""

import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


class MCPClient:
    def __init__(self, server: str):
        self.server = server
        # e.g. http://localhost:5000

    def call(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Calling MCP %s action %s", self.server, action)
        # note: real implementation would post JSON
        return {"status": "ok"}
