import logging
from modules import api_client
from modules.utils import format_bytes

logger = logging.getLogger(__name__)

async def get_leaderboard_data(token):
    url = "https://api.bringyour.com/stats/leaderboard"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "*/*",
        "Content-Type": "application/json",
    }

    data = await api_client.post(url, headers=headers, json_data={})

    if "error" in data:
        return {
            "valid": False,
            "reason": data["error"].get("message", "Unknown error"),
            "network_error": data["error"].get("error_type") == "network_error"
        }

    if "earners" in data:
        earners = data["earners"]
        for earner in earners:
            mib = earner.get("net_mib_count", 0)
            bytes_val = int(mib * 1000 * 1000)
            earner["formatted_transfer"] = format_bytes(bytes_val)

        return {"valid": True, "earners": earners}
    else:
        return {"valid": False, "reason": "Missing required fields (earners)"}
