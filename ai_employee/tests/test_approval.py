"""Tests for approval workflow."""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch
from ai_employee.actions.approval import Approvals


def test_request_approval():
    """Test creating an approval request."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        
        with patch('ai_employee.utils.config.VAULT_PATH', tmppath), \
             patch('ai_employee.utils.config.DRY_RUN', False), \
             patch('ai_employee.utils.config.TEST_MODE', False):
            approvals = Approvals()
            approvals.request("test_approval", "Send email to alice@example.com")
            
            # Check file was created
            pending_file = tmppath / "Pending_Approval" / "test_approval"
            assert pending_file.exists()
            
            content = pending_file.read_text()
            assert "status: pending" in content
            assert "Send email" in content


def test_consume_approvals():
    """Test consuming (reading) approved items."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        
        with patch('ai_employee.utils.config.VAULT_PATH', tmppath), \
             patch('ai_employee.utils.config.DRY_RUN', False), \
             patch('ai_employee.utils.config.TEST_MODE', False):
            approvals = Approvals()
            
            # Create an approved item
            (tmppath / "Approved").mkdir(exist_ok=True)
            (tmppath / "Approved" / "test.md").write_text("approved content")
            
            items = approvals.consume()
            assert len(items) > 0
