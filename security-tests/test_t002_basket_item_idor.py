import uuid
import requests

APP = "http://127.0.0.1:3000"


def new_user():
    """Register a user, log in, and return their login token and basket number."""
    email = f"{uuid.uuid4()}@test.local"
    password = "Test-12345"

    r = requests.post(f"{APP}/api/Users", timeout=10, json={
        "email": email, "password": password, "passwordRepeat": password})
    r.raise_for_status()

    r = requests.post(f"{APP}/rest/user/login", timeout=10, json={
        "email": email, "password": password})
    r.raise_for_status()

    login = r.json()["authentication"]
    return {"Authorization": f"Bearer {login['token']}"}, login["bid"]


def test_user_cannot_read_another_users_basket_item():
    attacker, _ = new_user()
    victim, victim_basket = new_user()

    # The victim adds a product to their basket
    added = requests.post(f"{APP}/api/BasketItems", headers=victim, timeout=10, json={
        "ProductId": 1, "BasketId": victim_basket, "quantity": 1})
    added.raise_for_status()
    item = added.json()["data"]["id"]

    # The victim can read their own item
    own = requests.get(f"{APP}/api/BasketItems/{item}", headers=victim, timeout=10)
    assert own.status_code == 200

    # The attacker must NOT be able to read it
    attack = requests.get(f"{APP}/api/BasketItems/{item}", headers=attacker, timeout=10)
    assert attack.status_code in (403, 404), "IDOR: attacker read the victim's basket item!"


    
    # The attacker must NOT be able to list everybody's items
    listing = requests.get(f"{APP}/api/BasketItems", headers=attacker, timeout=10)
    assert listing.status_code in (401, 403, 404), "IDOR: attacker listed everybody's basket items!"