import re

import pytest
from playwright.sync_api import Page, expect

from api.accounts import read_account_state
from fixtures.customer import Contact, Credentials
from pages.account_services import AccountServicesMenu
from pages.bill_pay import BillPayPage
from pages.login import LoginPage
from pages.routes import page_url


# Terminal colors. RESET returns the text to its normal appearance.
BLUE = "\033[1;34m"
CYAN = "\033[36m"
DIM = "\033[2m"
GREEN = "\033[1;32m"
RESET = "\033[0m"

# Step 11 is automated: each variation gets a fresh page and its own pytest result.
@pytest.mark.parametrize(
    ("variation", "amount"),
    [
        pytest.param("empty", "", id="empty"),
        pytest.param("zero", "0.00", id="zero"),
        pytest.param("negative", "-25.00", id="negative"),
        pytest.param("nonnumeric", "abc", id="nonnumeric"),
    ],
)
def test_tc42_val_billpay_invalid_amount(
    page: Page, credentials: Credentials, base_url: str, variation: str, amount: str
) -> None:
    """Reject invalid bill payments without changing the source account.

    Requires valid saved credentials and an existing account. Run TC-44 if the
    saved credentials are rejected. Run sequentially without other account changes.
    """
    login = LoginPage(page)
    menu = AccountServicesMenu(page)
    bill_pay = BillPayPage(page)

    print(f"\n{BLUE}=================================================={RESET}")
    print(f"{BLUE}       ◆ TC-42: BILL PAY INVALID PAYMENT AMOUNTS{RESET}")
    print(f"{BLUE}=================================================={RESET}")
    print(f"{DIM}    ↳ Automated variation: {variation}; amount: {amount!r}{RESET}")

    print(f"\n{CYAN}› [1] Log in with valid customer credentials{RESET}")
    print(f"{DIM}    ↳ Expected: Customer is authenticated successfully.{RESET}")
    login.sign_in(credentials)
    expect(
        menu.logout,
        "TC-42 setup failed: valid saved credentials are required. "
        "If ParaBank rejects them, run TC-44 to register a fresh customer.",
    ).to_be_visible(timeout=10_000)
    expect(login.panel).to_be_hidden()

    print(f"\n{CYAN}› [2] Navigate to Bill Pay{RESET}")
    print(f"{DIM}    ↳ Expected: The Bill Pay page loads successfully.{RESET}")
    menu.bill_pay.click()
    expect(bill_pay.heading).to_be_visible()
    expect(bill_pay.form).to_be_visible()

    print(f"\n{CYAN}› [3] Enter valid payee name and address information{RESET}")
    print(f"{DIM}    ↳ Expected: Payee name, address, and required phone number are entered.{RESET}")
    bill_pay.fill_payee_details(f"TC42 Utilities {variation}", Contact())

    print(f"\n{CYAN}› [4] Enter valid payee account information{RESET}")
    print(f"{DIM}    ↳ Expected: Both payee account fields contain the same numeric value.{RESET}")
    payee_account = "123456789"
    bill_pay.payee_account.fill(payee_account)
    bill_pay.verify_account.fill(payee_account)
    expect(bill_pay.payee_account).to_have_value(payee_account)
    expect(bill_pay.verify_account).to_have_value(payee_account)

    print(f"\n{CYAN}› [5] Select a valid source account{RESET}")
    print(f"{DIM}    ↳ Expected: An existing source account is selected successfully.{RESET}")
    source_account = bill_pay.select_first_source()
    expect(bill_pay.source).to_have_value(source_account)
    starting_balance, starting_transaction_ids = read_account_state(page.request, source_account)
    print(f"{DIM}    ↳ Source {source_account}; starting balance: ${starting_balance:.2f}{RESET}")

    print(f"\n{CYAN}› [6] Enter the payment amount for this variation{RESET}")
    print(f"{DIM}    ↳ Expected: The amount field contains {amount!r}.{RESET}")
    bill_pay.amount.fill(amount)
    expect(bill_pay.amount).to_have_value(amount)

    print(f"\n{CYAN}› [7] Submit the bill payment{RESET}")
    print(f"{DIM}    ↳ Expected: The application validates the payment amount.{RESET}")
    bill_pay.send_payment.click()
    # Wait for an actual outcome before checking that confirmation is absent.
    expect(bill_pay.outcome, f"No payment or validation outcome appeared for {variation}.").to_have_count(
        1, timeout=35_000
    )

    print(f"\n{CYAN}› [8] Verify the invalid payment was not processed{RESET}")
    print(f"{DIM}    ↳ Expected: No success confirmation, balance change, or new transaction.{RESET}")
    ending_balance, ending_transaction_ids = read_account_state(page.request, source_account)
    new_transaction_ids = ending_transaction_ids - starting_transaction_ids
    print(f"{DIM}    ↳ Balance: ${starting_balance:.2f} → ${ending_balance:.2f}{RESET}")
    print(f"{DIM}    ↳ New transaction IDs: {sorted(new_transaction_ids)}{RESET}")
    expect(
        bill_pay.confirmation,
        f"Invalid {variation} amount {amount!r} must not produce payment confirmation. "
        f"Balance: {starting_balance} -> {ending_balance}; "
        f"new transaction IDs: {sorted(new_transaction_ids)}.",
    ).to_be_hidden()
    assert ending_balance == starting_balance, (
        f"Invalid {variation} amount changed account {source_account}: "
        f"expected ${starting_balance:.2f}, found ${ending_balance:.2f}."
    )
    # A zero-dollar payment can create a transaction without changing the balance.
    assert ending_transaction_ids == starting_transaction_ids, (
        f"Invalid {variation} amount changed transaction history. "
        f"New IDs: {sorted(new_transaction_ids)}; "
        f"missing IDs: {sorted(starting_transaction_ids - ending_transaction_ids)}."
    )

    print(f"\n{CYAN}› [9] Verify an appropriate validation message{RESET}")
    print(f"{DIM}    ↳ Expected: Feedback identifies the amount as required or invalid.{RESET}")
    if variation == "empty":
        feedback = bill_pay.empty_amount
        expect(feedback).to_be_visible()
        expect(feedback).to_have_text("The amount cannot be empty.")
    elif variation == "nonnumeric":
        feedback = bill_pay.invalid_amount
        expect(feedback).to_be_visible()
        expect(feedback).to_have_text("Please enter a valid amount.")
    else:
        feedback = bill_pay.amount_feedback
        expect(feedback).to_be_visible()
        expect(feedback).to_contain_text(re.compile(r"\bamount\b", re.IGNORECASE))
        expect(feedback).to_contain_text(re.compile(
            r"\b(?:invalid|required|positive)\b|valid amount|greater than (?:zero|0)",
            re.IGNORECASE,
        ))

    print(f"\n{CYAN}› [10] Verify the customer can correct the input{RESET}")
    print(f"{DIM}    ↳ Expected: Bill Pay remains usable and the amount can be changed to 25.00.{RESET}")
    expect(page).to_have_url(page_url(base_url, bill_pay.path))
    expect(bill_pay.form).to_be_visible()
    expect(bill_pay.amount).to_be_editable()
    bill_pay.amount.fill("25.00")
    expect(bill_pay.amount).to_have_value("25.00")
    # Check correction without sending a valid payment as part of this negative test.
    expect(bill_pay.send_payment).to_be_enabled()

    print(f"\n{GREEN}--------------------------------------------------{RESET}")
    print(f"{GREEN}✓ PASS: {variation} amount rejected; balance and history unchanged.{RESET}")
    print(f"{GREEN}--------------------------------------------------{RESET}")
