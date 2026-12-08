from playwright.sync_api import Page, expect

from data.customer import Customer, new_credentials
from pages.account_services import AccountServicesMenu
from pages.login import LoginPage
from pages.registration import RegistrationPage
from pages.routes import page_url
from utils.console import CYAN, DIM, RESET, print_pass, print_title


def test_tc44_new_user_account_creation(page: Page, base_url: str) -> None:
    """Register a customer through the UI and verify confirmation and account navigation."""
    login = LoginPage(page)
    registration = RegistrationPage(page)
    menu = AccountServicesMenu(page)

    print_title("TC-44: ACCOUNT CREATION")

    print(f"\n{CYAN}› [1] Open the login page{RESET}")
    print(f"{DIM}    ↳ Expected: ParaBank login page is visible.{RESET}")
    login.open()

    print(f"\n{CYAN}› [2] Click Register{RESET}")
    print(f"{DIM}    ↳ Expected: Customer Registration is displayed.{RESET}")
    login.open_registration()

    expect(page).to_have_url(page_url(base_url, registration.path))

    # A fresh username avoids conflicts with accounts created by earlier runs.
    credentials = new_credentials()

    print(f"\n{CYAN}› [3] Enter customer information{RESET}")
    print(f"{DIM}    ↳ Expected: Personal and address fields are filled.{RESET}")
    registration.fill_customer_details(Customer())

    print(f"\n{CYAN}› [4] Enter a unique username{RESET}")
    print(f"{DIM}    ↳ Expected: Username appears in the field.{RESET}")
    print(f"{DIM}    ↳ Username: {credentials.username}{RESET}")
    registration.enter_username(credentials.username)

    print(f"\n{CYAN}› [5] Enter the password{RESET}")
    print(f"{DIM}    ↳ Expected: Password is entered and masked.{RESET}")
    registration.enter_password(credentials.password)

    print(f"\n{CYAN}› [6] Confirm the password{RESET}")
    print(f"{DIM}    ↳ Expected: Both password fields match.{RESET}")
    registration.repeat_password(credentials.password)

    print(f"\n{CYAN}› [7] Submit registration{RESET}")
    print(f"{DIM}    ↳ Expected: Registration request is submitted.{RESET}")
    registration.submit()

    print(f"\n{CYAN}› [8] Check the registration confirmation{RESET}")
    print(f"{DIM}    ↳ Expected: Account creation is confirmed.{RESET}")

    # Include the server response in captured test output to help diagnose failures.
    response_text = registration.panel.inner_text()
    print(f"{DIM}    ↳ Response:{RESET}")
    print(DIM + "      " + response_text.replace("\n", "\n      ") + RESET)

    # Wait for the success text before treating registration as successful.
    expect(registration.panel).to_contain_text(
        "Your account was created successfully."
    )

    # Use Accounts Overview in the sidebar as the check for authenticated navigation.
    print(f"\n{CYAN}› [9] Check authentication{RESET}")
    print(f"{DIM}    ↳ Expected: Accounts Overview navigation is visible.{RESET}")
    expect(menu.panel).to_contain_text(
        "Accounts Overview"
    )

    print_pass("Account created and account navigation verified.")
    print(f"{DIM}    ↳ Username: {credentials.username}{RESET}")
    # Keep the generated password out of console output.
    print(f"{DIM}    ↳ Password: [hidden]{RESET}")
