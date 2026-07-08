"""Business Brain — Task Runner Abstraction
Wraps FastAPI BackgroundTasks for local execution, with structure to easily swap to Celery for Docker/Prod.
"""
from __future__ import annotations

from typing import Callable, Any
from fastapi import BackgroundTasks

class TaskRunner:
    """
    In development, this uses FastAPI's in-process BackgroundTasks.
    For production, this can be swapped out to dispatch to a Celery worker.
    """
    def __init__(self, background_tasks: BackgroundTasks = None):
        self.background_tasks = background_tasks

    def dispatch(self, func: Callable, *args: Any, **kwargs: Any) -> None:
        """Dispatch a background task."""
        if self.background_tasks:
            self.background_tasks.add_task(func, *args, **kwargs)
        else:
            # Fallback if no BackgroundTasks provided (e.g., calling from outside a request)
            # In a real Celery setup, this would be: func.delay(*args, **kwargs)
            import asyncio
            if asyncio.iscoroutinefunction(func):
                asyncio.create_task(func(*args, **kwargs))
            else:
                # Run sync func in a thread
                asyncio.get_event_loop().run_in_executor(None, lambda: func(*args, **kwargs))

# To use in routes:
# @router.post("/do-something")
# async def do_something(bg_tasks: BackgroundTasks):
#     runner = TaskRunner(bg_tasks)
#     runner.dispatch(my_heavy_function, arg1)
