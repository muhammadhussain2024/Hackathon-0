"""Integration tests for complete workflow."""

import pytest
import tempfile
import json
from datetime import datetime
from pathlib import Path
from unittest.mock import patch, MagicMock

from ai_employee.orchestrator import Orchestrator
from ai_employee.reasoning.planner import Planner
from ai_employee.reasoning.claude_integration import ClaudeClient
from ai_employee.actions.approval import Approvals
from ai_employee.actions.executor import ActionExecutor


@pytest.fixture
def temp_vault():
    """Create temporary vault for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        # Create vault structure
        for subdir in ["Needs_Action", "Plans", "Pending_Approval", "Approved", "Done", "Logs"]:
            (tmppath / subdir).mkdir()
        yield tmppath


def test_full_workflow_simple_task(temp_vault):
    """Test end-to-end workflow for simple (auto-execute) task."""
    with patch('ai_employee.utils.config.VAULT_PATH', temp_vault), \
         patch('ai_employee.utils.config.DRY_RUN', False), \
         patch('ai_employee.utils.config.TEST_MODE', False):
        # 1. Create task
        task_file = temp_vault / "Needs_Action" / "simple_task.md"
        task_file.write_text("""---
source: manual
priority: normal
---

Create a summary report
""")
        assert task_file.exists()
        
        # 2. Initialize planner
        claude_mock = MagicMock(spec=ClaudeClient)
        claude_mock.plan.return_value = {
            "title": "Create summary",
            "plan": ["step1", "step2"],
            "sensitive": False,
        }
        
        planner = Planner(claude=claude_mock)
        
        # 3. Process task
        planner.process_file(task_file)
        
        # 4. Verify plan was created
        plan_file = temp_vault / "Plans" / "plan_simple_task.md"
        assert plan_file.exists()
        
        # 5. Verify task moved to done
        done_file = temp_vault / "Done" / "simple_task.md"
        assert done_file.exists()


def test_full_workflow_sensitive_task(temp_vault):
    """Test end-to-end workflow for sensitive task requiring approval."""
    with patch('ai_employee.utils.config.VAULT_PATH', temp_vault), \
         patch('ai_employee.utils.config.DRY_RUN', False), \
         patch('ai_employee.utils.config.TEST_MODE', False):
        # 1. Create sensitive task
        task_file = temp_vault / "Needs_Action" / "payment_task.md"
        task_file.write_text("""---
source: manual
priority: high
---

Send $50,000 payment to client
""")
        
        # 2. Mock Claude to detect as sensitive
        claude_mock = MagicMock(spec=ClaudeClient)
        claude_mock.plan.return_value = {
            "title": "Send payment",
            "plan": ["verify", "send"],
            "sensitive": True,
        }
        
        planner = Planner(claude=claude_mock)
        
        # 3. Process task
        planner.process_file(task_file)
        
        # 4. Verify approval request created
        approval_file = temp_vault / "Pending_Approval" / "payment_task.md"
        assert approval_file.exists()
        
        # 5. Verify task still in needs_action OR moved to approval
        # (depends on implementation)
        assert not (temp_vault / "Done" / "payment_task.md").exists()


def test_approval_workflow(temp_vault):
    """Test approval consumption and execution."""
    with patch('ai_employee.utils.config.VAULT_PATH', temp_vault), \
         patch('ai_employee.utils.config.DRY_RUN', False), \
         patch('ai_employee.utils.config.TEST_MODE', False):
        # 1. Create approved item
        approved_file = temp_vault / "Approved" / "test_approval.md"
        approved_file.write_text("""---
title: Test action
status: approved
---

Content
""")
        
        # 2. Get approvals
        approvals = Approvals()
        items = approvals.consume()
        
        # 3. Verify item found
        assert len(items) > 0
        assert items[0].name == "test_approval.md"


def test_action_executor_logging(temp_vault):
    """Test that actions are logged to JSON."""
    with patch('ai_employee.utils.config.VAULT_PATH', temp_vault), \
         patch('ai_employee.utils.config.DRY_RUN', False), \
         patch('ai_employee.utils.config.TEST_MODE', False):
        executor = ActionExecutor()
        
        # Execute action (dry-run)
        result = executor.execute_email_send(
            recipient="test@example.com",
            subject="Test",
            body="Test body"
        )
        
        assert result is True
        
        # Verify log entry created
        log_filename = datetime.now().strftime("%Y-%m-%d.json")
        log_file = temp_vault / "Logs" / log_filename
        assert log_file.exists()
        
        # Parse log
        with open(log_file) as f:
            log_entry = json.loads(f.readline())
        
        assert log_entry["action_type"] == "email_send"
        assert "test@example.com" in str(log_entry["details"])


def test_orchestrator_cycle(temp_vault):
    """Test one complete orchestrator cycle."""
    with patch('ai_employee.utils.config.VAULT_PATH', temp_vault), \
         patch('ai_employee.utils.config.DRY_RUN', False), \
         patch('ai_employee.utils.config.TEST_MODE', False):
        # 1. Create test task
        task_file = temp_vault / "Needs_Action" / "test.md"
        task_file.write_text("---\nsource: test\n---\nTest task")
        
        # 2. Mock Claude by patching the planner's client class
        with patch('ai_employee.reasoning.planner.ClaudeClient') as claude_mock_class:
            claude_mock = MagicMock()
            claude_mock.plan.return_value = {
                "title": "Test",
                "plan": ["step1"],
                "sensitive": False,
            }
            claude_mock_class.return_value = claude_mock
            
            # 3. Run one cycle
            orch = Orchestrator()
            orch.run_once()
            
            # 4. Verify cycle completed (no exceptions)
            assert True  # If we get here, cycle completed successfully


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
