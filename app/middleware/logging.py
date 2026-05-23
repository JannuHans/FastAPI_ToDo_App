import time

from fastapi import Request


async def log_requests(
    request: Request,
    call_next
):

    start_time = time.time()

    # Request info
    method = request.method
    url = request.url.path

    print(f"Request: {method} {url}")

    # Process request
    response = await call_next(request)

    process_time = time.time() - start_time

    print(
        f"Completed in {process_time:.4f} sec"
    )

    # Add custom header
    response.headers["X-Process-Time"] = str(
        process_time
    )

    return response