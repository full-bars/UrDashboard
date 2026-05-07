import aiohttp
import asyncio
import logging
from tenacity import (
    retry,
    stop_after_attempt,
    wait_fixed,
    retry_if_exception_type,
    before_sleep_log,
)

logger = logging.getLogger(__name__)

class AsyncAPIError(Exception):
    def __init__(self, message, status_code=None, error_type="upstream_error"):
        super().__init__(message)
        self.status_code = status_code
        self.error_type = error_type

@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(2),
    retry=retry_if_exception_type((AsyncAPIError, aiohttp.ClientError, asyncio.TimeoutError)),
    before_sleep=before_sleep_log(logger, logging.INFO),
    reraise=True
)
async def _perform_request(method, url, **kwargs):
    timeout = aiohttp.ClientTimeout(total=kwargs.pop("timeout", 10))
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            async with session.request(method, url, **kwargs) as response:
                if response.status >= 500:
                    raise AsyncAPIError(
                        f"Server returned {response.status}", 
                        status_code=response.status
                    )
                
                content_type = response.headers.get("Content-Type", "").lower()
                if "application/json" not in content_type:
                    text = await response.text()
                    content_start = text.strip().lower()[:100]
                    if content_start.startswith(("<html", "<!doctype html")) or "gateway time-out" in content_start:
                        raise AsyncAPIError(
                            f"Server returned HTML content instead of JSON",
                            status_code=response.status
                        )
                
                try:
                    data = await response.json()
                    if "error" in data and isinstance(data["error"], dict):
                        data["error"]["status_code"] = response.status
                        data["error"]["error_type"] = "upstream_error"
                    return data
                except Exception:
                    return {
                        "error": {
                            "message": "Invalid response from Main Upstream Provider.",
                            "status_code": response.status,
                            "error_type": "parse_error",
                        }
                    }
        except aiohttp.ClientConnectorError as e:
            raise AsyncAPIError(f"Connection failed: {str(e)}", error_type="network_error")
        except asyncio.TimeoutError:
            raise AsyncAPIError("Connection timeout", error_type="network_error")

async def get(url, headers=None, timeout=10):
    try:
        return await _perform_request("GET", url, headers=headers, timeout=timeout)
    except Exception as e:
        return _format_error(e)

async def post(url, json_data=None, headers=None, timeout=10):
    try:
        return await _perform_request("POST", url, json=json_data, headers=headers, timeout=timeout)
    except Exception as e:
        return _format_error(e)

def _format_error(e):
    if isinstance(e, AsyncAPIError):
        return {
            "error": {
                "message": str(e),
                "status_code": e.status_code,
                "error_type": e.error_type,
            }
        }
    return {
        "error": {
            "message": f"Unexpected error: {str(e)}",
            "status_code": None,
            "error_type": "network_error",
        }
    }
