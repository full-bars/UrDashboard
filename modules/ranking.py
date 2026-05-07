import logging
from modules import api_client
from modules.utils import format_bytes

logger = logging.getLogger(__name__)

async def get_ranking_data(token):
    url = "https://api.bringyour.com/network/ranking"
    headers = {"Authorization": f"Bearer {token}", "Accept": "*/*"}

    data = await api_client.get(url, headers=headers)

    if "error" in data:
        return {
            "valid": False,
            "reason": data["error"].get("message", "Unknown error"),
            "network_error": data["error"].get("error_type") == "network_error"
        }

    if "network_ranking" in data:
        ranking = data["network_ranking"]
        mib = ranking.get("net_mib_count", 0)
        bytes_val = int(mib * 1000 * 1000)
        ranking["formatted_transfer"] = format_bytes(bytes_val)

        return {"valid": True, "ranking": ranking}
    else:
        return {
            "valid": False,
            "reason": "Missing required fields (network_ranking)",
        }
