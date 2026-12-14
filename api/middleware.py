
import logging
import time

from fastapi import Request


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("api.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("food_delivery_api")


async def request_logging_middleware(
    request: Request,
    call_next
):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        process_time = (
            time.perf_counter() - start_time
        ) * 1000

        response.headers["X-Process-Time-ms"] = (
            str(round(process_time, 2))
        )

        logger.info(
            "%s %s | Status: %s | Time: %.2f ms",
            request.method,
            request.url.path,
            response.status_code,
            process_time
        )

        return response

    except Exception:
        process_time = (
            time.perf_counter() - start_time
        ) * 1000

        logger.exception(
            "%s %s | Failed | Time: %.2f ms",
            request.method,
            request.url.path,
            process_time
        )

        raise
