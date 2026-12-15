import asyncio
import time

async def sleeper(name, seconds):
    print(f"{name} starting")
    await asyncio.sleep(seconds)
    print(f"{name} done after {seconds} seconds")
    return seconds

async def main():
    # result1 = await sleeper("first", 1)
    # result2 = await sleeper("second", 2)
    # result3 = await sleeper("third", 3)

    result1 = asyncio.create_task(sleeper("first", 1))
    result2 = asyncio.create_task(sleeper("second", 2))
    result3 = asyncio.create_task(sleeper("third", 3))

    start = time.perf_counter()

    results = await asyncio.gather(result1, result2, result3)

    end = time.perf_counter()

    # print(f"sequential total: {end - start}")
    print(f"Total time: {end - start}")
    print(results)

if __name__ == "__main__":
    asyncio.run(main())
