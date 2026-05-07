import logging
from modules import api_client

logger = logging.getLogger(__name__)

async def get_reliability_data(token):
    url = "https://api.bringyour.com/transfer/reliability"
    headers = {"Authorization": f"Bearer {token}", "Accept": "*/*"}

    data = await api_client.get(url, headers=headers)

    if "error" in data:
        return {
            "valid": False,
            "reason": data["error"].get("message", "Unknown error"),
            "network_error": data["error"].get("error_type") == "network_error"
        }

    return {"valid": True, "reliability": data}
