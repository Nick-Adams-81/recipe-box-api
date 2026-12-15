import asyncio
import httpx

BASE_URL = "http://127.0.0.1:5001"

async def fetch_nutrition(food: str, client: httpx.AsyncClient) -> dict:
    url = f"{BASE_URL}/nutrition/{food}"
    resp = await client.get(url)
    resp.raise_for_status()
    return resp.json()

async def fetch_with_timeout(food: str, client: httpx.AsyncClient) -> dict:
    try:
        return await asyncio.wait_for(
            fetch_nutrition(food, client),
            timeout=1.5
        )
    except asyncio.TimeoutError:
        return {"ingredient": food, "error": "timeout"}
    except httpx.RequestError:
        return {"ingredient": food, "error": "connection_failed"}

async def main():
    foods = ["rice", "banana", "chicken"]
    async with httpx.AsyncClient() as client:
        tasks = [fetch_with_timeout(food, client) for food in foods]
        results = await asyncio.gather(*tasks)
        print(results)

if __name__ == "__main__":
    asyncio.run(main())