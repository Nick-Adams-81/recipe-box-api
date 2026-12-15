import asyncio
import time

async def one():
    print("one start")
    await asyncio.sleep(0.5)
    print("one mid")
    await asyncio.sleep(0.5)
    print("one end")

async def two():
    print("two start")
    await asyncio.sleep(0.5)
    print("two mid")
    await asyncio.sleep(0.5)
    print("two end")

async def main():
    one_coro = one()
    two_coro = two()
    await one_coro
    await two_coro

if __name__ == "__main__":
    start = time.perf_counter()
    asyncio.run(main())
    end = time.perf_counter()
    print(f"elapsed time: {end - start}")

