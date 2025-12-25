#!/usr/bin/env python3
"""
Test script for Manus-inspired features

Tests the new automation modules before running with Discord bot.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.libs.task_scheduler import TaskScheduler
from app.libs.context_monitor import ContextMonitor
from app.libs.research_agent import ResearchAgent


async def test_task_scheduler():
    """Test task scheduler functionality"""
    print("\n🧪 Testing Task Scheduler...")
    
    # Create mock bot
    class MockBot:
        async def fetch_user(self, user_id):
            return None
    
    bot = MockBot()
    scheduler = TaskScheduler(bot)
    
    # Schedule a test task
    task_id = await scheduler.schedule_task(
        user_id=123456789,
        name="Test Task",
        command="!test",
        schedule_type="once",
        time="23:59"
    )
    
    print(f"✅ Scheduled task: {task_id[:8]}...")
    
    # List tasks
    tasks = scheduler.list_tasks()
    print(f"✅ Found {len(tasks)} tasks")
    
    # Get task details
    task = scheduler.get_task(task_id)
    if task:
        print(f"✅ Task details: {task.name}, next_run: {task.next_run}")
    
    # Cancel task
    await scheduler.cancel_task(task_id)
    print("✅ Task cancelled")
    
    print("✅ Task Scheduler: PASSED\n")


async def test_context_monitor():
    """Test context monitor functionality"""
    print("🧪 Testing Context Monitor...")
    
    monitor = ContextMonitor()
    
    # Get context
    context = await monitor.get_context()
    
    print(f"✅ Current directory: {context.current_directory}")
    print(f"✅ Workspace root: {context.workspace_root}")
    
    if context.git.current_branch:
        print(f"✅ Git branch: {context.git.current_branch}")
    
    if context.python.python_version:
        print(f"✅ Python version: {context.python.python_version}")
    
    if context.terminal.last_command:
        print(f"✅ Last command: {context.terminal.last_command[:50]}...")
    
    # Test formatting
    summary = monitor.format_context_summary()
    print(f"✅ Context summary:\n{summary}")
    
    print("✅ Context Monitor: PASSED\n")


async def test_research_agent():
    """Test research agent functionality"""
    print("🧪 Testing Research Agent...")
    
    agent = ResearchAgent()
    
    # Test tool suggestions
    tools = agent.suggest_tools("web")
    print(f"✅ Found {len(tools)} web tools")
    if tools:
        print(f"   Example: {tools[0].name} - {tools[0].description}")
    
    # Test challenge analysis
    description = "This is a web challenge with SQL injection vulnerability"
    analysis = agent.analyze_challenge_type(description)
    print("✅ Challenge analysis:")
    print(f"   Category: {analysis['category']}")
    print(f"   Confidence: {analysis['confidence']:.0%}")
    print(f"   Keywords: {', '.join(analysis['keywords'])}")
    
    # Test tool suggestions with keywords
    pickle_tools = agent.suggest_tools("pickle", ["deserialization", "rce"])
    print(f"✅ Found {len(pickle_tools)} pickle tools")
    
    print("✅ Research Agent: PASSED\n")


async def test_integration():
    """Test integration between modules"""
    print("🧪 Testing Integration...")
    
    # Test that modules can work together
    monitor = ContextMonitor()
    agent = ResearchAgent()
    
    context = await monitor.get_context()
    
    # If in a git repo, suggest relevant research
    if context.git.repository_path:
        print("✅ In git repository, could research git-related topics")
    
    # Analyze based on current directory
    if 'ctf' in context.current_directory.lower():
        tools = agent.suggest_tools("web")
        print(f"✅ CTF directory detected, suggested {len(tools)} tools")
    
    print("✅ Integration: PASSED\n")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("MANUS-INSPIRED FEATURES TEST SUITE")
    print("=" * 60)
    
    try:
        await test_task_scheduler()
        await test_context_monitor()
        await test_research_agent()
        await test_integration()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        print("\n🚀 Ready to start the bot!")
        print("Run: python bot.py")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
