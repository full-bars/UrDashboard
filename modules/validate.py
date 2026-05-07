from modules import user

async def validate_token(token):
    return await user.get_user_data(token)
