from modules import api_client

async def login_with_code(auth_code):
    url = "https://api.bringyour.com/auth/code-login"
    payload = {"auth_code": auth_code}
    return await api_client.post(url, json_data=payload)

async def login_with_password(username, password):
    url = "https://api.bringyour.com/auth/login-with-password"
    payload = {"user_auth": username, "password": password}
    return await api_client.post(url, json_data=payload)
