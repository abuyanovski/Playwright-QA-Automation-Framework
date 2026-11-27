import re

from playwright.sync_api import Page, expect

from fixtures.customer import Credentials
from pages.account_details import AccountDetailsPage
from pages.account_services import AccountServicesMenu
from pages.accounts_overview import AccountsOverviewPage
from pages.login import LoginPage
from pages.open_account import OpenAccountPage


# Terminal colors. RESET returns the text to its normal appearance.
BLUE = "\033[1;34m"
CYAN = "\033[36m"
DIM = "\033[2m"
GREEN = "\033[1;32m"
RESET = "\033[0m"


def test_tc45_open_new_savings(page: Page, credentials: Credentials) -> None:
    """Open a savings account using saved credentials and verify its details."""
    login = LoginPage(page)
    menu = AccountServicesMenu(page)
    overview = AccountsOverviewPage(page)
    details = AccountDetailsPage(page)
    opening = OpenAccountPage(page)

    print(f"\n{BLUE}=================================================={RESET}")
    print(f"{BLUE}          ◆ TC-45: OPEN NEW SAVINGS ACCOUNT{RESET}")
    print(f"{BLUE}=================================================={RESET}")

    print(f"\n{CYAN}› Setup: Log in with the saved credentials{RESET}")
    print(f"{DIM}    ↳ Expected: Account services and Log Out are visible.{RESET}")
    login.sign_in(credentials)
    expect(menu.logout).to_be_visible()
    expect(login.panel).to_be_hidden()

    print(f"\n{CYAN}› [1] Navigate to Accounts Overview{RESET}")
    print(f"{DIM}    ↳ Expected: An existing account number and balance are displayed.{RESET}")
    menu.overview.click()
    expect(overview.heading).to_be_visible()
    expect(overview.table).to_be_visible()
    # Ignore the total row and wait for an account row to finish loading.
    existing_account_link = overview.account_link_at(0)
    expect(existing_account_link).to_have_text(re.compile(r"^\d+$"))
    original_account_number = existing_account_link.inner_text().strip()
    existing_balance = overview.balance_cell(original_account_number)
    expect(existing_balance).to_be_visible()
    expect(existing_balance).to_have_text(re.compile(r"\$-?[\d,]+\.\d{2}"))

    print(f"\n{CYAN}› [2] Record the existing account number{RESET}")
    print(f"{DIM}    ↳ Expected: The original account number is available for comparison.{RESET}")
    print(f"{DIM}    ↳ Original account: {original_account_number}{RESET}")

    print(f"\n{CYAN}› [3] Open New Account from the account services menu{RESET}")
    print(f"{DIM}    ↳ Expected: The Open New Account page is displayed.{RESET}")
    menu.open_account.click()
    expect(opening.heading).to_be_visible()

    print(f"\n{CYAN}› [4] Select SAVINGS as the account type{RESET}")
    print(f"{DIM}    ↳ Expected: SAVINGS is selected as the new account type.{RESET}")
    opening.account_type.select_option(label="SAVINGS")
    expect(opening.selected_type).to_have_text("SAVINGS")

    print(f"\n{CYAN}› [5] Select the existing funding account{RESET}")
    print(f"{DIM}    ↳ Expected: The recorded account is selected as the funding source.{RESET}")
    opening.funding_account.select_option(label=original_account_number)
    expect(opening.funding_account).to_have_value(original_account_number)

    print(f"\n{CYAN}› [6] Click Open New Account{RESET}")
    print(f"{DIM}    ↳ Expected: The account-opening request is submitted.{RESET}")
    opening.submit.click()

    print(f"\n{CYAN}› [7] Verify the account creation confirmation{RESET}")
    print(f"{DIM}    ↳ Expected: A message confirms the new account was opened successfully.{RESET}")
    expect(opening.confirmation).to_be_visible()
    expect(opening.panel).to_contain_text(
        "Congratulations, your account is now open."
    )

    print(f"\n{CYAN}› [8] Capture the new account number{RESET}")
    print(f"{DIM}    ↳ Expected: The new account number differs from the original.{RESET}")
    new_account_link = opening.new_account
    expect(new_account_link).to_be_visible()
    expect(new_account_link).to_have_text(re.compile(r"^\d+$"))
    new_account_number = new_account_link.inner_text().strip()
    assert new_account_number != original_account_number, (
        "The new savings account number must differ from the original account number."
    )
    print(f"{DIM}    ↳ New savings account: {new_account_number}{RESET}")

    print(f"\n{CYAN}› [9] Click the new account number{RESET}")
    print(f"{DIM}    ↳ Expected: The new account's details page is displayed.{RESET}")
    new_account_link.click()
    expect(details.heading).to_be_visible()

    print(f"\n{CYAN}› [10] Verify the new account type and information{RESET}")
    print(f"{DIM}    ↳ Expected: The account number matches and the account type is SAVINGS.{RESET}")
    expect(details.account_id).to_have_text(new_account_number)
    expect(details.account_type).to_have_text("SAVINGS")

    print(f"\n{GREEN}--------------------------------------------------{RESET}")
    print(f"{GREEN}✓ PASS: New savings account opened and details verified.{RESET}")
    print(f"{GREEN}--------------------------------------------------{RESET}")
