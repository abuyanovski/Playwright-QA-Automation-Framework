import pytest
from playwright.sync_api import Page, expect

from data.customer import Credentials
from pages.accounts_overview import AccountsOverviewPage
from pages.login import LoginPage
from pages.routes import page_url
from utils.console import CYAN, DIM, RESET, print_pass, print_title


# Known ParaBank defect PB-001 (docs/known-defects.md). The marker covers only the
# rejection checks in steps 5-7, whose messages start with "Incorrect credentials";
# a failure anywhere else still fails the run. It is not strict because this case
# passed on November 16, so a pass is reported as XPASS instead of failing CI.
@pytest.mark.xfail(
    raises=pytest.RaisesExc(AssertionError, match=r"^Incorrect credentials"),
    reason="PB-001: invalid login opened another customer's account",
    strict=False,
)
def test_tc40_invalid_login(page: Page, credentials: Credentials, base_url: str) -> None:
    """Verify that incorrect credentials do not grant account access."""
    login = LoginPage(page)
    overview = AccountsOverviewPage(page)

    # Use incorrect variants of the new customer's credentials for this negative test.
    invalid_username = f"{credentials.username}_invalid"
    invalid_password = f"{credentials.password}_invalid"

    print_title("TC-40: INVALID LOGIN")

    print(f"\n{CYAN}› [1] Open the login page{RESET}")
    print(f"{DIM}    ↳ Expected: ParaBank login page is visible.{RESET}")
    login.open()
    expect(login.logo).to_be_visible()

    print(f"\n{CYAN}› [2] Enter the incorrect username{RESET}")
    print(f"{DIM}    ↳ Expected: Username appears in the field.{RESET}")
    login.enter_username(invalid_username)

    print(f"\n{CYAN}› [3] Enter the incorrect password{RESET}")
    print(f"{DIM}    ↳ Expected: Password is entered and masked.{RESET}")
    login.enter_password(invalid_password)

    print(f"\n{CYAN}› [4] Click Log In{RESET}")
    print(f"{DIM}    ↳ Expected: Login request is submitted.{RESET}")
    login.submit()

    # Wait for the server's answer first. The login panel and the hidden account
    # table already look correct before the login request completes.
    print(f"\n{CYAN}› [5] Check the login error{RESET}")
    print(f"{DIM}    ↳ Expected: A login error is displayed.{RESET}")
    expect(login.error_message, "Incorrect credentials did not show a login error.").to_be_visible()

    print(f"\n{CYAN}› [6] Check that login is rejected{RESET}")
    print(f"{DIM}    ↳ Expected: User stays outside the account area.{RESET}")
    expect(login.panel, "Incorrect credentials closed the login panel.").to_be_visible()

    print(f"\n{CYAN}› [7] Check that Accounts Overview is blocked{RESET}")
    print(f"{DIM}    ↳ Expected: No accounts or balances are visible.{RESET}")
    expect(page, "Incorrect credentials opened Accounts Overview.").not_to_have_url(
        page_url(base_url, overview.path)
    )
    expect(overview.table, "Incorrect credentials showed account information.").to_be_hidden()

    print_pass("Invalid-login checks completed.")
