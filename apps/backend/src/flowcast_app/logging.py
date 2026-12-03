"""Bounded local operational logging, no feature/result arrays or paths."""

import json
import logging

logger = logging.getLogger("flowcast_app")


def request_log(request_id, operation, status, duration_seconds, rows=0):
    logger.info(
        json.dumps(
            {
                "request_id": request_id,
                "operation": operation,
                "status": status,
                "duration_seconds": duration_seconds,
                "rows": rows,
            }
        )
    )
