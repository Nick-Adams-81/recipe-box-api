import asyncio
import time

def blocking():
    time.sleep(1)

async def async_sleep():
    await asyncio.sleep(1)

async def main():
    start = time.perf_counter()

    # VERSION 1: blocking, sequential
    blocking()
    blocking()

    end = time.perf_counter()
    print("blocking elapsed:", end - start)

    start = time.perf_counter()

    # VERSION 2: async, overlapped
    await asyncio.gather(
        async_sleep(),
        async_sleep(),
    )

    end = time.perf_counter()
    print("async elapsed:", end - start)

asyncio.run(main())