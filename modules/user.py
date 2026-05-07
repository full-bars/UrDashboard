import logging
from modules import api_client

logger = logging.getLogger(__name__)

async def get_user_data(token):
    url = "https://api.bringyour.com/network/user"
    headers = {"Authorization": f"Bearer {token}", "Accept": "*/*"}

    data = await api_client.get(url, headers=headers)

    if "error" in data:
        return {
            "valid": False,
            "reason": data["error"].get("message", "Unknown error"),
            "network_error": data["error"].get("error_type") == "network_error"
        }

    if "network_user" in data:
        user_data = data["network_user"]
        if "user_auth" in user_data and "network_name" in user_data:
            return {
                "valid": True,
                "user_auth": user_data["user_auth"],
                "network_name": user_data["network_name"],
            }
        else:
            return {
                "valid": False,
                "reason": "Missing required fields inside network_user",
            }
    else:
        return {
            "valid": False,
            "reason": "Missing required fields (network_user)",
        }
