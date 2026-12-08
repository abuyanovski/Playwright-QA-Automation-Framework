import json
from decimal import Decimal

from playwright.sync_api import APIRequestContext

from api.rate_limit import send_with_retry


JSON = {"Accept": "application/json"}
# ParaBank's account type codes follow its AccountType enum: CHECKING, SAVINGS, LOAN.
SAVINGS = 1


def parse_transactions(body: str) -> list[dict]:
    """Read an account activity response body as a list of transactions.

    For an account with no transactions, ParaBank can answer HTTP 200 with an
    empty body instead of an empty JSON list.
    """
    return json.loads(body) if body.strip() else []


def read_account_state(request: APIRequestContext, account_id: str) -> tuple[Decimal, set[int]]:
    """Use the browser session and its base URL without leaving the current page."""
    account_path = f"services_proxy/bank/accounts/{account_id}"
    account = send_with_retry(request.get, account_path, headers=JSON)
    assert account.ok, f"Could not read account {account_id}: HTTP {account.status}."
    transactions = send_with_retry(
        request.get, f"{account_path}/transactions/month/All/type/All", headers=JSON
    )
    assert transactions.ok, f"Could not read account {account_id} activity: HTTP {transactions.status}."
    balance = Decimal(str(account.json()["balance"]))
    return balance, {transaction["id"] for transaction in parse_transactions(transactions.text())}


def list_account_ids(request: APIRequestContext, customer_id: int) -> list[str]:
    """Return the customer's account numbers in the order ParaBank lists them."""
    response = send_with_retry(
        request.get, f"services_proxy/bank/customers/{customer_id}/accounts", headers=JSON
    )
    assert response.ok, f"Could not list accounts for customer {customer_id}: HTTP {response.status}."
    return [str(account["id"]) for account in response.json()]


def open_account(
    request: APIRequestContext, customer_id: int, from_account_id: str, account_type: int = SAVINGS
) -> str:
    """Open an account the same way the Open New Account page does."""
    response = send_with_retry(
        request.post,
        "services_proxy/bank/createAccount",
        params={"customerId": customer_id, "newAccountType": account_type, "fromAccountId": from_account_id},
        headers=JSON,
    )
    assert response.ok, f"Could not open an account funded from {from_account_id}: HTTP {response.status}."
    return str(response.json()["id"])
