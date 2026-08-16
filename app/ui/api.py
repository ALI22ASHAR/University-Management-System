import requests

from app.ui.session import session


API_URL = "http://127.0.0.1:8000"


def get(endpoint: str):

    return requests.get(
        f"{API_URL}{endpoint}",
        headers=session.get_auth_headers()
    )


def post(endpoint: str, data: dict):

    return requests.post(
        f"{API_URL}{endpoint}",
        json=data,
        headers=session.get_auth_headers()
    )


def put(endpoint: str, data: dict):

    return requests.put(
        f"{API_URL}{endpoint}",
        json=data,
        headers=session.get_auth_headers()
    )