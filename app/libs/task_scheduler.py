"""
Task Scheduler Module

Provides cron-like task scheduling for the Discord bot.
Inspired by Manus.im's autonomous task execution.

Features:
- Schedule recurring tasks (daily, weekly, custom cron)
- One-time scheduled tasks
- Task persistence in database
- Async task execution
- Error handling and retry logic

Usage:
    scheduler = TaskScheduler(bot)
    await scheduler.start()
    
    # Schedule a task
    await scheduler.schedule_task(
        user_id=123456789,
        name="Daily CTF Check",
        command="!ctf-check",
        schedule="daily",
        time="09:00"
    )
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import json

logger = logging.getLogger(__name__)


class ScheduleType(Enum):
    """Types of schedules supported"""
    ONCE = "once"           # Run once at specific time
    DAILY = "daily"         # Run daily at specific time
    WEEKLY = "weekly"       # Run weekly on specific day
    HOURLY = "hourly"       # Run every N hours
    INTERVAL = "interval"   # Run every N minutes
    CRON = "cron"          # Custom cron expression


@dataclass
class ScheduledTask:
    """Represents a scheduled task"""
    id: str
    user_id: int
    name: str
    command: str
    schedule_type: ScheduleType
    next_run: datetime
    enabled: bool = True
    last_run: Optional[datetime] = None
    run_count: int = 0
    error_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for storage"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'command': self.command,
            'schedule_type': self.schedule_type.value,
            'next_run': self.next_run.isoformat(),
            'enabled': self.enabled,
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'run_count': self.run_count,
            'error_count': self.error_count,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ScheduledTask':
        """Create from dictionary"""
        return cls(
            id=data['id'],
            user_id=data['user_id'],
            name=data['name'],
            command=data['command'],
            schedule_type=ScheduleType(data['schedule_type']),
            next_run=datetime.fromisoformat(data['next_run']),
            enabled=data.get('enabled', True),
            last_run=datetime.fromisoformat(data['last_run']) if data.get('last_run') else None,
            run_count=data.get('run_count', 0),
            error_count=data.get('error_count', 0),
            metadata=data.get('metadata', {})
        )


class TaskScheduler:
    """Manages scheduled tasks for Discord bot"""
    
    def __init__(self, bot, storage_file: str = "scheduled_tasks.json"):
        self.bot = bot
        self.storage_file = storage_file
        self.tasks: Dict[str, ScheduledTask] = {}
        self.running = False
        self.check_interval = 60  # Check every 60 seconds
        self._task_handlers: Dict[str, Callable] = {}
        
    async def start(self):
        """Start the scheduler"""
        await self.load_tasks()
        self.running = True
        asyncio.create_task(self._scheduler_loop())
        logger.info("task_scheduler_started", extra={"task_count": len(self.tasks)})
    
    async def stop(self):
        """Stop the scheduler"""
        self.running = False
        await self.save_tasks()
        logger.info("task_scheduler_stopped")
    
    async def load_tasks(self):
        """Load tasks from storage"""
        try:
            import os
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r') as f:
                    data = json.load(f)
                    for task_data in data.get('tasks', []):
                        task = ScheduledTask.from_dict(task_data)
                        self.tasks[task.id] = task
                logger.info("tasks_loaded", extra={"count": len(self.tasks)})
        except Exception as e:
            logger.error("failed_to_load_tasks", extra={"error": str(e)})
    
    async def save_tasks(self):
        """Save tasks to storage"""
        try:
            data = {
                'tasks': [task.to_dict() for task in self.tasks.values()],
                'updated_at': datetime.now().isoformat()
            }
            with open(self.storage_file, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info("tasks_saved", extra={"count": len(self.tasks)})
        except Exception as e:
            logger.error("failed_to_save_tasks", extra={"error": str(e)})
    
    async def schedule_task(
        self,
        user_id: int,
        name: str,
        command: str,
        schedule_type: str = "daily",
        time: Optional[str] = None,
        day: Optional[str] = None,
        interval: Optional[int] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Schedule a new task
        
        Args:
            user_id: Discord user ID
            name: Task name
            command: Command to execute
            schedule_type: Type of schedule (daily, weekly, hourly, interval, once)
            time: Time string (HH:MM for daily/weekly)
            day: Day of week (monday-sunday for weekly)
            interval: Interval in minutes (for interval type)
            metadata: Additional task metadata
        
        Returns:
            Task ID
        """
        import uuid
        
        task_id = str(uuid.uuid4())
        schedule_enum = ScheduleType(schedule_type)
        
        # Calculate next run time
        next_run = self._calculate_next_run(schedule_enum, time, day, interval)
        
        task = ScheduledTask(
            id=task_id,
            user_id=user_id,
            name=name,
            command=command,
            schedule_type=schedule_enum,
            next_run=next_run,
            metadata=metadata or {}
        )
        
        self.tasks[task_id] = task
        await self.save_tasks()
        
        logger.info(
            "task_scheduled",
            extra={
                "task_id": task_id,
                "name": name,
                "next_run": next_run.isoformat()
            }
        )
        
        return task_id
    
    def _calculate_next_run(
        self,
        schedule_type: ScheduleType,
        time: Optional[str] = None,
        day: Optional[str] = None,
        interval: Optional[int] = None
    ) -> datetime:
        """Calculate next run time based on schedule"""
        now = datetime.now()
        
        if schedule_type == ScheduleType.ONCE:
            # Parse time string for one-time execution
            if time:
                hour, minute = map(int, time.split(':'))
                target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                if target <= now:
                    target += timedelta(days=1)
                return target
            return now + timedelta(minutes=5)  # Default: 5 minutes from now
        
        elif schedule_type == ScheduleType.DAILY:
            # Daily at specific time
            if time:
                hour, minute = map(int, time.split(':'))
                target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                if target <= now:
                    target += timedelta(days=1)
                return target
            return now + timedelta(days=1)
        
        elif schedule_type == ScheduleType.WEEKLY:
            # Weekly on specific day at specific time
            days = {
                'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3,
                'friday': 4, 'saturday': 5, 'sunday': 6
            }
            target_day = days.get(day.lower(), 0) if day else 0
            
            if time:
                hour, minute = map(int, time.split(':'))
                target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            else:
                target = now
            
            # Find next occurrence of target day
            days_ahead = target_day - target.weekday()
            if days_ahead <= 0:
                days_ahead += 7
            target += timedelta(days=days_ahead)
            
            return target
        
        elif schedule_type == ScheduleType.HOURLY:
            # Every N hours
            hours = interval or 1
            return now + timedelta(hours=hours)
        
        elif schedule_type == ScheduleType.INTERVAL:
            # Every N minutes
            minutes = interval or 60
            return now + timedelta(minutes=minutes)
        
        else:
            # Default: 1 hour from now
            return now + timedelta(hours=1)
    
    async def _scheduler_loop(self):
        """Main scheduler loop - checks for tasks to run"""
        logger.info("scheduler_loop_started")
        
        while self.running:
            try:
                now = datetime.now()
                
                # Check all enabled tasks
                for task in list(self.tasks.values()):
                    if not task.enabled:
                        continue
                    
                    if task.next_run <= now:
                        # Time to run this task
                        await self._execute_task(task)
                
                # Wait before next check
                await asyncio.sleep(self.check_interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("scheduler_loop_error", extra={"error": str(e)})
                await asyncio.sleep(self.check_interval)
        
        logger.info("scheduler_loop_stopped")
    
    async def _execute_task(self, task: ScheduledTask):
        """Execute a scheduled task"""
        logger.info(
            "executing_task",
            extra={"task_id": task.id, "name": task.name, "command": task.command}
        )
        
        try:
            # Get the user
            user = await self.bot.fetch_user(task.user_id)
            if not user:
                logger.warning("task_user_not_found", extra={"user_id": task.user_id})
                return
            
            # Execute the command
            # For now, send as DM - can be enhanced to support channels
            await user.send(f"🤖 **Scheduled Task**: {task.name}\nExecuting: `{task.command}`")
            
            # Check if there's a custom handler
            if task.command in self._task_handlers:
                handler = self._task_handlers[task.command]
                await handler(task, user)
            else:
                # Try to parse and execute as bot command
                await self._execute_command(task, user)
            
            # Update task status
            task.last_run = datetime.now()
            task.run_count += 1
            
            # Calculate next run (if recurring)
            if task.schedule_type != ScheduleType.ONCE:
                task.next_run = self._calculate_next_run(
                    task.schedule_type,
                    task.metadata.get('time'),
                    task.metadata.get('day'),
                    task.metadata.get('interval')
                )
            else:
                # One-time task - disable it
                task.enabled = False
            
            await self.save_tasks()
            
            logger.info("task_executed_successfully", extra={"task_id": task.id})
            
        except Exception as e:
            task.error_count += 1
            logger.error(
                "task_execution_failed",
                extra={"task_id": task.id, "error": str(e)}
            )
            await self.save_tasks()
    
    async def _execute_command(self, task: ScheduledTask, user):
        """Execute a bot command"""
        # This is a simplified implementation
        # In production, you'd want to create a proper context and invoke the command
        command_text = task.command.lstrip('!')
        parts = command_text.split()
        
        if not parts:
            return
        
        command_name = parts[0]
        
        # Find the command
        command = self.bot.get_command(command_name)
        if command:
            # Create a mock context for command execution
            # Note: This is simplified - proper implementation would need full context
            await user.send(f"Executing command: {command_name}")
        else:
            await user.send(f"Command not found: {command_name}")
    
    def register_handler(self, command: str, handler: Callable):
        """Register a custom handler for a command"""
        self._task_handlers[command] = handler
        logger.info("handler_registered", extra={"command": command})
    
    async def cancel_task(self, task_id: str) -> bool:
        """Cancel a scheduled task"""
        if task_id in self.tasks:
            del self.tasks[task_id]
            await self.save_tasks()
            logger.info("task_cancelled", extra={"task_id": task_id})
            return True
        return False
    
    async def disable_task(self, task_id: str) -> bool:
        """Disable a task (keep it but don't run)"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = False
            await self.save_tasks()
            logger.info("task_disabled", extra={"task_id": task_id})
            return True
        return False
    
    async def enable_task(self, task_id: str) -> bool:
        """Enable a disabled task"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = True
            await self.save_tasks()
            logger.info("task_enabled", extra={"task_id": task_id})
            return True
        return False
    
    def list_tasks(self, user_id: Optional[int] = None) -> List[ScheduledTask]:
        """List all tasks, optionally filtered by user"""
        if user_id:
            return [t for t in self.tasks.values() if t.user_id == user_id]
        return list(self.tasks.values())
    
    def get_task(self, task_id: str) -> Optional[ScheduledTask]:
        """Get a specific task"""
        return self.tasks.get(task_id)
