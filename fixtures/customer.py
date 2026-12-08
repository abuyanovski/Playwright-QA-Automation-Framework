"""Per-test ParaBank customers, so every test runs alone and in any order."""
from collections.abc import Iterator

import pytest
from playwright.sync_api import APIRequestContext, Playwright

from api.accounts import list_account_ids, open_account
from api.customers import read_customer_id, register_customer
from data.customer import Credentials, Customer, new_credentials


@pytest.fixture
def customer_api(playwright: Playwright, base_url: str) -> Iterator[APIRequestContext]:
    """An HTTP session for test setup, kept apart from the browser.

    ParaBank signs a session in as soon as registration succeeds. Keeping that
    session out of the browser means each test still starts at the login page.
    """
    context = playwright.request.new_context(base_url=base_url)
    yield context
    context.dispose()


@pytest.fixture
def credentials(customer_api: APIRequestContext) -> Credentials:
    """Register a new customer for this test. ParaBank opens one account for them."""
    credentials = new_credentials()
    register_customer(customer_api, Customer(), credentials)
    return credentials


@pytest.fixture
def second_account(customer_api: APIRequestContext, credentials: Credentials) -> str:
    """Open a savings account funded from the customer's first account.

    Requesting credentials registers the customer first, which also signs in
    customer_api for the account service calls below.
    """
    customer_id = read_customer_id(customer_api)
    first_account = list_account_ids(customer_api, customer_id)[0]
    return open_account(customer_api, customer_id, first_account)
