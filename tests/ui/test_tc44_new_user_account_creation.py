from pathlib import Path

from playwright.sync_api import Page, expect

from fixtures.customer import Customer, new_credentials, save_credentials
from pages.account_services import AccountServicesMenu
from pages.login import LoginPage
from pages.registration import RegistrationPage
from pages.routes import page_url


# Terminal colors. RESET returns the text to its normal appearance.
BLUE = "\033[1;34m"
CYAN = "\033[36m"
DIM = "\033[2m"
GREEN = "\033[1;32m"
RESET = "\033[0m"


def test_tc44_new_user_account_creation(
    page: Page, base_url: str, credentials_file: Path
) -> None:
    """Register a customer, verify success and login, then save the credentials."""
    login = LoginPage(page)
    registration = RegistrationPage(page)
    menu = AccountServicesMenu(page)

    print(f"\n{BLUE}=================================================={RESET}")
    print(f"{BLUE}           ◆ TC-44: ACCOUNT CREATION{RESET}")
    print(f"{BLUE}=================================================={RESET}")

    print(f"\n{CYAN}› [1] Open the login page{RESET}")
    print(f"{DIM}    ↳ Expected: ParaBank login page is visible.{RESET}")
    login.open()

    print(f"\n{CYAN}› [2] Click Register{RESET}")
    print(f"{DIM}    ↳ Expected: Customer Registration is displayed.{RESET}")
    login.register.click()

    expect(page).to_have_url(page_url(base_url, registration.path))

    # A fresh username avoids conflicts with accounts created by earlier runs.
    credentials = new_credentials()

    # Act: use fixed sample customer data for the registration profile.
    print(f"\n{CYAN}› [3] Enter customer information{RESET}")
    print(f"{DIM}    ↳ Expected: Personal and address fields are filled.{RESET}")
    registration.fill_customer_details(Customer())

    print(f"\n{CYAN}› [4] Enter a unique username{RESET}")
    print(f"{DIM}    ↳ Expected: Username appears in the field.{RESET}")
    print(f"{DIM}    ↳ Username: {credentials.username}{RESET}")
    registration.username.fill(credentials.username)

    print(f"\n{CYAN}› [5] Enter the password{RESET}")
    print(f"{DIM}    ↳ Expected: Password is entered and masked.{RESET}")
    registration.password.fill(credentials.password)

    # Reuse the password variable so the confirmation matches the original entry.
    print(f"\n{CYAN}› [6] Confirm the password{RESET}")
    print(f"{DIM}    ↳ Expected: Both password fields match.{RESET}")
    registration.confirm_password.fill(credentials.password)

    print(f"\n{CYAN}› [7] Submit registration{RESET}")
    print(f"{DIM}    ↳ Expected: Registration request is submitted.{RESET}")
    registration.register.click()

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

    # Replace the credentials for future login tests only after both checks pass.
    save_credentials(credentials, credentials_file)

    print(f"\n{GREEN}--------------------------------------------------{RESET}")
    print(f"{GREEN}✓ PASS: Account created and credentials saved.{RESET}")
    print(f"{GREEN}--------------------------------------------------{RESET}")
    print(f"{DIM}    ↳ Username: {credentials.username}{RESET}")
    # The password is saved in the credentials file but kept out of console output.
    print(f"{DIM}    ↳ Password: [hidden]{RESET}")
