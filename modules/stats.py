import logging
from modules import api_client

logger = logging.getLogger(__name__)

async def get_transfer_stats(token):
    url = "https://api.bringyour.com/transfer/stats"
    headers = {"Authorization": f"Bearer {token}", "Accept": "*/*"}

    data = await api_client.get(url, headers=headers)

    if "error" in data:
        return {
            "valid": False,
            "reason": data["error"].get("message", "Unknown error"),
            "network_error": data["error"].get("error_type") == "network_error"
        }

    if "paid_bytes_provided" in data and "unpaid_bytes_provided" in data:
        return {
            "valid": True,
            "paid": data["paid_bytes_provided"],
            "unpaid": data["unpaid_bytes_provided"],
            "raw": data,
        }
    else:
        return {"valid": False, "reason": "Missing required fields"}
