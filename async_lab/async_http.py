import httpx
import asyncio

async def fetch_one():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://127.0.0.1:5001/nutrition/chicken")
    return response.text

async def fetch_three_sequential():
    result1 = await fetch_one()
    result2 = await fetch_one()
    result3 = await fetch_one()

    results = [result1, result2, result3]
    return results

async def fetch_three_concurrent():
    task1 = asyncio.create_task(fetch_one())
    task2 = asyncio.create_task(fetch_one())
    task3 = asyncio.create_task(fetch_one())

    tasks = await asyncio.gather(task1, task2, task3)
    return tasks

async def main():
    result = await fetch_three_concurrent()
    print(result)

if __name__ == "__main__":
    asyncio.run(main())