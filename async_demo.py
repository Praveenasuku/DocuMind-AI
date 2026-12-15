
import asyncio
import time

from fastapi import FastAPI

app = FastAPI(
    title="Async Programming Demo",
    description="Learning async and await in FastAPI",
    version="1.0"
)


# 1. NORMAL PYTHON FUNCTION
def normal_task():
    print("Normal task started")

    time.sleep(3)

    print("Normal task completed")

    return "Normal task finished"


# 2. ASYNCHRONOUS FUNCTION
async def async_task():
    print("Async task started")

    await asyncio.sleep(3)

    print("Async task completed")

    return "Async task finished"


# 3. ASYNCHRONOUS TASK WITH PARAMETERS
async def student_task(name: str, seconds: int):

    print(f"{name} started")

    await asyncio.sleep(seconds)

    print(f"{name} completed")

    return {
        "student": name,
        "status": "completed",
        "waiting_time": seconds
    }


# 4. NORMAL FASTAPI ENDPOINT
@app.get("/normal")
def normal_endpoint():

    start = time.time()

    result = normal_task()

    end = time.time()

    return {
        "result": result,
        "execution_time": round(end - start, 2)
    }


# 5. ASYNC FASTAPI ENDPOINT
@app.get("/async")
async def async_endpoint():

    start = time.time()

    result = await async_task()

    end = time.time()

    return {
        "result": result,
        "execution_time": round(end - start, 2)
    }


# 6. RUN MULTIPLE ASYNC TASKS
@app.get("/parallel")
async def parallel_endpoint():

    start = time.time()

    results = await asyncio.gather(
        student_task("Student A", 3),
        student_task("Student B", 2),
        student_task("Student C", 1)
    )

    end = time.time()

    return {
        "message": "All tasks completed",
        "results": results,
        "total_execution_time": round(end - start, 2)
    }


# 7. SIMPLE ASYNC ENDPOINT
@app.get("/hello")
async def hello():

    return {
        "message": "Hello! This is an asynchronous API"
    }
