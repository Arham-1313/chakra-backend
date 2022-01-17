import requests
import json
from chakra_auth.utils.auth_creds import CLIENT_ID, SECRET_TOKEN, GRANT_TYPE, REDIRECT_URI, SCOPE, AUTH_TOKEN_URL, AUTH_USER_DATA_URL
from rest_framework import status


def exchange_code(code: str):
    """
    Utility function to fetch data of chakra users from 
    omniport backend using oauth2.

    :param code: The code received when user is redirected 

    Returns:
        dict: user data
    """
    data = {
        "client_id": CLIENT_ID,
        "client_secret": SECRET_TOKEN,
        "grant_type": GRANT_TYPE,
        "redirect_uri": REDIRECT_URI,
        "code": code,
        "scope": SCOPE
    }

    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }

    res = requests.post(AUTH_TOKEN_URL, data=data, headers=headers)
    credentials = res.json()

    if credentials.get("error") != None:
        return (None, credentials)

    access_token = credentials.get("access_token")
    params = {
        "Authorization": f"Bearer {access_token}"
    }
    res = requests.get(AUTH_USER_DATA_URL, headers=params)
    if res.status_code == status.HTTP_200_OK:
        return (res.json(), "success")
    return (None, res.json())
