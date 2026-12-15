import asyncio

async def do_stuff():
    print("inside do stuff")
    return "done"

async def main():
    print("about to call do_stuff")
    coro = do_stuff()
    print("after calling coro: ", coro)
    result = await coro
    print("result from do_stuff: ", result)

if __name__ == "__main__":
    asyncio.run(main())