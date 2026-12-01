from uuid import uuid4

import pytest
from playwright.sync_api import expect


@pytest.fixture
def account():
    username = f"browser_{uuid4().hex}"
    return {
        "username": username,
        "email": f"{username}@example.com",
        "first_name": "Browser",
        "last_name": "Tester",
        "password": "SecurePass123!",
    }


def fill_registration(page, base_url, account):
    page.goto(f"{base_url}register")
    page.get_by_label("Username", exact=True).fill(account["username"])
    page.get_by_label("Email", exact=True).fill(account["email"])
    page.get_by_label("First Name", exact=True).fill(account["first_name"])
    page.get_by_label("Last Name", exact=True).fill(account["last_name"])
    page.get_by_label("Password", exact=True).fill(account["password"])


def submit_form(page, url, button_name):
    with page.expect_response(
        lambda response: response.url == url and response.request.method == "POST"
    ) as pending:
        page.get_by_role("button", name=button_name).click()
    return pending.value


def fill_login(page, email, password):
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_label("Password", exact=True).fill(password)


def test_register_and_login(page, fastapi_server, account):
    fill_registration(page, fastapi_server, account)
    registration = submit_form(page, f"{fastapi_server}register", "Register")

    assert registration.status == 201
    expect(page.get_by_text("Registration successful!", exact=False)).to_be_visible()
    expect(page).to_have_url(f"{fastapi_server}login")

    fill_login(page, account["email"], account["password"])
    login = submit_form(page, f"{fastapi_server}login", "Sign in")

    assert login.status == 200
    token = login.json()["access_token"]
    assert len(token.split(".")) == 3
    expect(page).to_have_url(f"{fastapi_server}dashboard")
    assert page.evaluate("localStorage.getItem('access_token')") == token


def test_registration_shows_short_password_error(page, fastapi_server, account):
    fill_registration(page, fastapi_server, {**account, "password": "Short1!"})
    page.get_by_role("button", name="Register").click()

    expect(page.get_by_role("alert")).to_contain_text("at least 8 characters")
    expect(page).to_have_url(f"{fastapi_server}register")


def test_login_shows_wrong_password_error(page, fastapi_server, account):
    registration = page.request.post(f"{fastapi_server}register", data=account)
    assert registration.status == 201

    page.goto(f"{fastapi_server}login")
    fill_login(page, account["email"], "wrong")
    login = submit_form(page, f"{fastapi_server}login", "Sign in")

    assert login.status == 401
    expect(page.get_by_role("alert")).to_have_text("Invalid email or password")
    assert page.evaluate("localStorage.getItem('access_token')") is None
