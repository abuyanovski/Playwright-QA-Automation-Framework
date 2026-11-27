from decimal import Decimal

from playwright.sync_api import APIRequestContext


def read_account_state(request: APIRequestContext, account_id: str) -> tuple[Decimal, set[int]]:
    """Use the browser session and its base URL without leaving the current page."""
    account_path = f"services_proxy/bank/accounts/{account_id}"
    headers = {"Accept": "application/json"}
    account = request.get(account_path, headers=headers)
    assert account.ok, f"Could not read account {account_id}: HTTP {account.status}."
    transactions = request.get(f"{account_path}/transactions/month/All/type/All", headers=headers)
    assert transactions.ok, f"Could not read account {account_id} activity: HTTP {transactions.status}."
    balance = Decimal(str(account.json()["balance"]))
    return balance, {transaction["id"] for transaction in transactions.json()}
