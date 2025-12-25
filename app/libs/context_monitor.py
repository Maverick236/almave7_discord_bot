"""
Context Monitor Module

Tracks workspace context to enable smart, context-aware commands.
Inspired by Manus.im's active session awareness.

Features:
- Track active terminal sessions and commands
- Monitor open files and directories
- Git status tracking
- Python environment detection
- Docker container status
- System resource usage

Usage:
    monitor = ContextMonitor()
    await monitor.start()
    context = await monitor.get_context()
"""

import asyncio
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


@dataclass
class TerminalContext:
    """Information about terminal session"""
    last_command: Optional[str] = None
    last_output: Optional[str] = None
    last_error: Optional[str] = None
    exit_code: Optional[int] = None
    working_directory: Optional[str] = None
    shell: Optional[str] = None
    timestamp: Optional[datetime] = None


@dataclass
class GitContext:
    """Information about git repository"""
    repository_path: Optional[str] = None
    current_branch: Optional[str] = None
    status: Optional[str] = None
    uncommitted_changes: int = 0
    unpushed_commits: int = 0
    remote_url: Optional[str] = None


@dataclass
class PythonContext:
    """Information about Python environment"""
    python_version: Optional[str] = None
    virtual_env: Optional[str] = None
    active_env_path: Optional[str] = None
    installed_packages: List[str] = field(default_factory=list)


@dataclass
class DockerContext:
    """Information about Docker containers"""
    running_containers: List[Dict[str, str]] = field(default_factory=list)
    images: List[str] = field(default_factory=list)


@dataclass
class WorkspaceContext:
    """Complete workspace context"""
    workspace_root: str
    current_directory: str
    open_files: List[str] = field(default_factory=list)
    recent_files: List[str] = field(default_factory=list)
    terminal: TerminalContext = field(default_factory=TerminalContext)
    git: GitContext = field(default_factory=GitContext)
    python: PythonContext = field(default_factory=PythonContext)
    docker: DockerContext = field(default_factory=DockerContext)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'workspace_root': self.workspace_root,
            'current_directory': self.current_directory,
            'open_files': self.open_files,
            'recent_files': self.recent_files,
            'terminal': {
                'last_command': self.terminal.last_command,
                'last_error': self.terminal.last_error,
                'working_directory': self.terminal.working_directory,
                'exit_code': self.terminal.exit_code
            },
            'git': {
                'current_branch': self.git.current_branch,
                'uncommitted_changes': self.git.uncommitted_changes,
                'repository_path': self.git.repository_path
            },
            'python': {
                'python_version': self.python.python_version,
                'virtual_env': self.python.virtual_env,
                'active_env_path': self.python.active_env_path
            },
            'docker': {
                'running_containers': self.docker.running_containers
            },
            'timestamp': self.timestamp.isoformat()
        }


class ContextMonitor:
    """Monitors workspace context for smart assistance"""
    
    def __init__(self, workspace_root: Optional[str] = None):
        self.workspace_root = workspace_root or os.getcwd()
        self.context: Optional[WorkspaceContext] = None
        self.running = False
        self.update_interval = 30  # Update every 30 seconds
        
    async def start(self):
        """Start monitoring"""
        self.running = True
        asyncio.create_task(self._monitor_loop())
        logger.info("context_monitor_started", extra={"workspace": self.workspace_root})
    
    async def stop(self):
        """Stop monitoring"""
        self.running = False
        logger.info("context_monitor_stopped")
    
    async def get_context(self) -> WorkspaceContext:
        """Get current workspace context"""
        if not self.context:
            await self._update_context()
        return self.context
    
    async def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                await self._update_context()
                await asyncio.sleep(self.update_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("context_monitor_error", extra={"error": str(e)})
                await asyncio.sleep(self.update_interval)
    
    async def _update_context(self):
        """Update all context information"""
        try:
            self.context = WorkspaceContext(
                workspace_root=self.workspace_root,
                current_directory=os.getcwd()
            )
            
            # Update each context component
            await self._update_terminal_context()
            await self._update_git_context()
            await self._update_python_context()
            await self._update_docker_context()
            
            logger.debug("context_updated")
            
        except Exception as e:
            logger.error("failed_to_update_context", extra={"error": str(e)})
    
    async def _update_terminal_context(self):
        """Update terminal context"""
        try:
            # Read bash history
            history_file = Path.home() / ".bash_history"
            if history_file.exists():
                with open(history_file, 'r', errors='ignore') as f:
                    lines = f.readlines()
                    if lines:
                        self.context.terminal.last_command = lines[-1].strip()
            
            # Get current shell
            self.context.terminal.shell = os.environ.get('SHELL', '/bin/bash')
            self.context.terminal.working_directory = os.getcwd()
            self.context.terminal.timestamp = datetime.now()
            
        except Exception as e:
            logger.error("failed_to_update_terminal_context", extra={"error": str(e)})
    
    async def _update_git_context(self):
        """Update git context"""
        try:
            # Check if we're in a git repo
            result = await self._run_command(['git', 'rev-parse', '--show-toplevel'])
            if result['exit_code'] == 0:
                repo_path = result['stdout'].strip()
                self.context.git.repository_path = repo_path
                
                # Get current branch
                result = await self._run_command(['git', 'branch', '--show-current'])
                if result['exit_code'] == 0:
                    self.context.git.current_branch = result['stdout'].strip()
                
                # Get status
                result = await self._run_command(['git', 'status', '--short'])
                if result['exit_code'] == 0:
                    status_lines = result['stdout'].strip().split('\n')
                    self.context.git.uncommitted_changes = len([line for line in status_lines if line])
                    self.context.git.status = result['stdout'].strip()
                
                # Get remote URL
                result = await self._run_command(['git', 'remote', 'get-url', 'origin'])
                if result['exit_code'] == 0:
                    self.context.git.remote_url = result['stdout'].strip()
                
        except Exception as e:
            logger.error("failed_to_update_git_context", extra={"error": str(e)})
    
    async def _update_python_context(self):
        """Update Python context"""
        try:
            # Get Python version
            result = await self._run_command(['python3', '--version'])
            if result['exit_code'] == 0:
                self.context.python.python_version = result['stdout'].strip()
            
            # Check for virtual environment
            venv = os.environ.get('VIRTUAL_ENV')
            if venv:
                self.context.python.virtual_env = Path(venv).name
                self.context.python.active_env_path = venv
            
        except Exception as e:
            logger.error("failed_to_update_python_context", extra={"error": str(e)})
    
    async def _update_docker_context(self):
        """Update Docker context"""
        try:
            # Check if Docker is available
            result = await self._run_command(['docker', 'ps', '--format', '{{.Names}}|{{.Status}}|{{.Image}}'])
            if result['exit_code'] == 0 and result['stdout']:
                containers = []
                for line in result['stdout'].strip().split('\n'):
                    if line:
                        parts = line.split('|')
                        if len(parts) >= 3:
                            containers.append({
                                'name': parts[0],
                                'status': parts[1],
                                'image': parts[2]
                            })
                self.context.docker.running_containers = containers
            
        except Exception as e:
            # Docker might not be installed, which is fine
            logger.debug("docker_not_available", extra={"error": str(e)})
    
    async def _run_command(self, cmd: List[str], timeout: int = 5) -> Dict[str, Any]:
        """Run a shell command and return result"""
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
                
                return {
                    'exit_code': process.returncode,
                    'stdout': stdout.decode('utf-8', errors='ignore'),
                    'stderr': stderr.decode('utf-8', errors='ignore')
                }
            except asyncio.TimeoutError:
                process.kill()
                return {'exit_code': -1, 'stdout': '', 'stderr': 'Timeout'}
                
        except Exception as e:
            return {'exit_code': -1, 'stdout': '', 'stderr': str(e)}
    
    async def get_last_error(self) -> Optional[str]:
        """Get the last error from terminal"""
        if self.context and self.context.terminal.last_error:
            return self.context.terminal.last_error
        return None
    
    async def get_current_file(self) -> Optional[str]:
        """Get currently focused file (if detectable)"""
        # This would require integration with editor/IDE
        # For now, return most recent file in context
        if self.context and self.context.recent_files:
            return self.context.recent_files[0]
        return None
    
    def format_context_summary(self) -> str:
        """Format context as readable summary"""
        if not self.context:
            return "No context available"
        
        lines = [
            "📊 **Workspace Context**",
            f"📁 Directory: `{self.context.current_directory}`"
        ]
        
        if self.context.git.current_branch:
            lines.append(f"🌿 Git Branch: `{self.context.git.current_branch}`")
            if self.context.git.uncommitted_changes > 0:
                lines.append(f"   ⚠️  {self.context.git.uncommitted_changes} uncommitted changes")
        
        if self.context.python.virtual_env:
            lines.append(f"🐍 Python Env: `{self.context.python.virtual_env}`")
        
        if self.context.docker.running_containers:
            lines.append(f"🐳 Docker: {len(self.context.docker.running_containers)} containers running")
        
        if self.context.terminal.last_command:
            lines.append(f"⌨️  Last Command: `{self.context.terminal.last_command}`")
        
        return '\n'.join(lines)
