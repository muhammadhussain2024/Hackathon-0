"""Tests for configuration and utility modules."""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from ai_employee.utils.config import VAULT_PATH, DRY_RUN


def test_config_loads():
    """Test that config loads without errors."""
    assert VAULT_PATH is not None
    assert isinstance(VAULT_PATH, Path)


def test_dry_run_flag():
    """Test DRY_RUN flag parsing."""
    # Should be false by default unless set to 'true'
    assert isinstance(DRY_RUN, bool)
