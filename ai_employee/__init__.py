"""Top-level package for the Local-First Autonomous AI Employee.

This package exposes the main orchestrator and utilities. The architecture
is modular: watchers perceive changes, reasoning integrates with Claude Code,
and actions are executed through MCP servers. Logging and retry helpers are
located in :mod:`ai_employee.utils`.
"""

__version__ = "0.1.0"
