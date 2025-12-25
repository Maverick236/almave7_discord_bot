"""
Libs module for Discord bot automation features.

Provides Manus-inspired functionality:
- Task scheduling (task_scheduler.py)
- Context monitoring (context_monitor.py)
- Research agent (research_agent.py)
"""

from .task_scheduler import TaskScheduler, ScheduleType, ScheduledTask
from .context_monitor import ContextMonitor, WorkspaceContext
from .research_agent import ResearchAgent, ResearchResult, ToolSuggestion

__all__ = [
    'TaskScheduler',
    'ScheduleType',
    'ScheduledTask',
    'ContextMonitor',
    'WorkspaceContext',
    'ResearchAgent',
    'ResearchResult',
    'ToolSuggestion',
]
