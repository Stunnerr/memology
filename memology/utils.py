import asyncio
import functools
from datetime import datetime


def run_sync(func, *args, **kwargs):
    """Run a non-async function in a new thread and return an awaitable"""
    return asyncio.get_event_loop().run_in_executor(None, functools.partial(func, *args, **kwargs))

async def wait_until(ts):
    while True:
        diff = ts - datetime.now().timestamp()
        if diff <= 0:
            return
        elif diff <= 0.1:
            await asyncio.sleep(0.001)
        elif diff <= 0.5:
            await asyncio.sleep(0.01)
        elif diff <= 1.5:
            await asyncio.sleep(0.1)
        else:
            await asyncio.sleep(1)

async def serialize(obj):
    if isinstance(obj, list):
        return [x.__dict__ for x in obj]
    if isinstance(obj, dict):
        return {x: y.__dict__ for x, y in obj.items()}
    return obj.__dict__

async def verify_token(token):
    pass