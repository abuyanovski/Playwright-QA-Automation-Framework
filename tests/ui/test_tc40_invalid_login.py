from playwright.sync_api import Page, expect

from data.customer import Credentials
from pages.accounts_overview import AccountsOverviewPage
from pages.login import LoginPage
from pages.routes import page_url


# Terminal colors. RESET returns the text to its normal appearance.
BLUE = "\033[1;34m"
CYAN = "\033[36m"
DIM = "\033[2m"
GREEN = "\033[1;32m"
RESET = "\033[0m"


def test_tc40_invalid_login(page: Page, credentials: Credentials, base_url: str) -> None:
    """Verify that incorrect credentials do not grant account access."""
    login = LoginPage(page)
    overview = AccountsOverviewPage(page)

    # Use incorrect variants of the new customer's credentials for this negative test.
    invalid_username = f"{credentials.username}_invalid"
    invalid_password = f"{credentials.password}_invalid"

    print(f"\n{BLUE}=================================================={RESET}")
    print(f"{BLUE}             ◆ TC-40: INVALID LOGIN{RESET}")
    print(f"{BLUE}=================================================={RESET}")

    print(f"\n{CYAN}› [1] Open the login page{RESET}")
    print(f"{DIM}    ↳ Expected: ParaBank login page is visible.{RESET}")
    login.open()
    expect(login.logo).to_be_visible()

    print(f"\n{CYAN}› [2] Enter the incorrect username{RESET}")
    print(f"{DIM}    ↳ Expected: Username appears in the field.{RESET}")
    login.username.fill(invalid_username)

    print(f"\n{CYAN}› [3] Enter the incorrect password{RESET}")
    print(f"{DIM}    ↳ Expected: Password is entered and masked.{RESET}")
    login.password.fill(invalid_password)

    print(f"\n{CYAN}› [4] Click Log In{RESET}")
    print(f"{DIM}    ↳ Expected: Login request is submitted.{RESET}")
    login.submit()

    print(f"\n{CYAN}› [5] Check that login is rejected{RESET}")
    print(f"{DIM}    ↳ Expected: User stays outside the account area.{RESET}")
    expect(login.panel).to_be_visible()

    print(f"\n{CYAN}› [6] Check the login error{RESET}")
    print(f"{DIM}    ↳ Expected: A login error is displayed.{RESET}")
    expect(login.error_message).to_be_visible()

    print(f"\n{CYAN}› [7] Check that Accounts Overview is blocked{RESET}")
    print(f"{DIM}    ↳ Expected: No accounts or balances are visible.{RESET}")
    expect(page).not_to_have_url(page_url(base_url, overview.path))
    expect(overview.table).to_be_hidden()

    # Manual reminder: this test currently uses one invalid credential combination.
    print(f"\n{CYAN}↻ [8] Repeat with other invalid credentials (manual){RESET}")
    print(f"{DIM}    ↳ Expected: Each invalid combination is rejected.{RESET}")

    print(f"\n{GREEN}--------------------------------------------------{RESET}")
    print(f"{GREEN}✓ PASS: Invalid-login checks completed.{RESET}")
    print(f"{GREEN}--------------------------------------------------{RESET}")
