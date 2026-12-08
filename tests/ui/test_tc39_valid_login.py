from playwright.sync_api import Page, expect

from data.customer import Credentials
from pages.account_services import AccountServicesMenu
from pages.accounts_overview import AccountsOverviewPage
from pages.login import LoginPage
from pages.routes import page_url


# Terminal colors. RESET returns the text to its normal appearance.
BLUE = "\033[1;34m"
CYAN = "\033[36m"
DIM = "\033[2m"
GREEN = "\033[1;32m"
RESET = "\033[0m"


def test_tc39_valid_login(page: Page, credentials: Credentials, base_url: str) -> None:
    """Log in as a newly registered customer and verify account access."""
    login = LoginPage(page)
    overview = AccountsOverviewPage(page)
    menu = AccountServicesMenu(page)

    print(f"\n{BLUE}=================================================={RESET}")
    print(f"{BLUE}              ◆ TC-39: VALID LOGIN{RESET}")
    print(f"{BLUE}=================================================={RESET}")

    print(f"\n{CYAN}› [1] Open the login page{RESET}")
    print(f"{DIM}    ↳ Expected: ParaBank login page is visible.{RESET}")
    login.open()
    expect(login.logo).to_be_visible()

    print(f"\n{CYAN}› [2] Enter the customer's username{RESET}")
    print(f"{DIM}    ↳ Expected: Username appears in the field.{RESET}")
    login.username.fill(credentials.username)

    print(f"\n{CYAN}› [3] Enter the customer's password{RESET}")
    print(f"{DIM}    ↳ Expected: Password is entered and masked.{RESET}")
    login.password.fill(credentials.password)

    print(f"\n{CYAN}› [4] Click Log In{RESET}")
    print(f"{DIM}    ↳ Expected: Login request is submitted.{RESET}")
    login.submit()

    print(f"\n{CYAN}› [5] Check authentication{RESET}")
    print(f"{DIM}    ↳ Expected: Account area and Log Out are visible.{RESET}")
    expect(menu.logout).to_be_visible()
    expect(login.panel).to_be_hidden()

    print(f"\n{CYAN}› [6] Check for login errors{RESET}")
    print(f"{DIM}    ↳ Expected: No login error is displayed.{RESET}")
    expect(login.error_message).to_be_hidden()

    print(f"\n{CYAN}› [7] Check Accounts Overview{RESET}")
    print(f"{DIM}    ↳ Expected: Customer accounts and balances are visible.{RESET}")
    expect(page).to_have_url(page_url(base_url, overview.path))
    expect(overview.table).to_be_visible()

    # Manual reminder: this test currently uses one credential combination.
    print(f"\n{CYAN}↻ [8] Repeat with other valid accounts (manual){RESET}")
    print(f"{DIM}    ↳ Expected: Each valid account can log in.{RESET}")

    print(f"\n{GREEN}--------------------------------------------------{RESET}")
    print(f"{GREEN}✓ PASS: Login checks completed for the new customer.{RESET}")
    print(f"{GREEN}--------------------------------------------------{RESET}")
