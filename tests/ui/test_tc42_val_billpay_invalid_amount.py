import re

import pytest
from playwright.sync_api import Page, expect

from api.accounts import read_account_state
from data.customer import Contact, Credentials
from pages.account_services import AccountServicesMenu
from pages.bill_pay import BillPayPage
from pages.login import LoginPage
from pages.routes import page_url
from utils.console import CYAN, DIM, RESET, print_pass, print_title


# ParaBank has no message for zero or negative amounts, so those cases accept
# any wording that names the amount and rejects it.
AMOUNT_REJECTED = re.compile(
    r"(?=.*\bamount\b)(?=.*(?:\binvalid\b|\brequired\b|\bpositive\b|valid amount|greater than (?:zero|0)))",
    re.IGNORECASE,
)

# Known ParaBank defects (docs/known-defects.md). Each marker matches the failure
# message of one assertion, so a failure anywhere else, such as setup, login, or
# the balance and history checks, still fails the run. The markers are strict:
# if ParaBank fixes a defect, the unexpected pass fails CI as a reminder to
# remove its marker.
CONFIRMS_NON_POSITIVE_AMOUNT = pytest.mark.xfail(
    raises=pytest.RaisesExc(AssertionError, match=r"must not produce payment confirmation"),
    reason="PB-002: Bill Pay confirms zero and negative amounts",
    strict=True,
)
# (?s) lets .* cross the line breaks between Playwright's expected and actual values.
SERVER_ERROR_FOR_MIXED_AMOUNT = pytest.mark.xfail(
    raises=pytest.RaisesExc(
        AssertionError, match=r"(?s)^Wrong amount feedback.*Actual value: An internal error has occurred"
    ),
    reason="PB-003: Bill Pay shows a server error instead of amount feedback for 25abc",
    strict=True,
)


# Each variation gets a fresh page, its own customer, and its own pytest result.
@pytest.mark.parametrize(
    ("variation", "amount", "expected_feedback"),
    [
        pytest.param("empty", "", "The amount cannot be empty.", id="empty"),
        pytest.param("zero", "0.00", AMOUNT_REJECTED, id="zero", marks=CONFIRMS_NON_POSITIVE_AMOUNT),
        pytest.param("negative", "-25.00", AMOUNT_REJECTED, id="negative", marks=CONFIRMS_NON_POSITIVE_AMOUNT),
        pytest.param("nonnumeric", "abc", "Please enter a valid amount.", id="nonnumeric"),
        # The browser check uses parseFloat, which reads "25abc" as 25, so this
        # amount gets past the page's validation and reaches the server.
        pytest.param(
            "mixed", "25abc", "Please enter a valid amount.", id="mixed", marks=SERVER_ERROR_FOR_MIXED_AMOUNT
        ),
    ],
)
def test_tc42_val_billpay_invalid_amount(
    page: Page,
    credentials: Credentials,
    base_url: str,
    variation: str,
    amount: str,
    expected_feedback: str | re.Pattern[str],
) -> None:
    """Reject invalid bill payments without changing the source account.

    Each case registers its own customer, so no other test changes this account.
    """
    login = LoginPage(page)
    menu = AccountServicesMenu(page)
    bill_pay = BillPayPage(page)

    print_title("TC-42: BILL PAY INVALID PAYMENT AMOUNTS")
    print(f"{DIM}    ↳ Automated variation: {variation}; amount: {amount!r}{RESET}")

    print(f"\n{CYAN}› [1] Log in with valid customer credentials{RESET}")
    print(f"{DIM}    ↳ Expected: Customer is authenticated successfully.{RESET}")
    login.sign_in(credentials)
    expect(
        menu.logout,
        "TC-42 setup failed: the newly registered customer could not log in.",
    ).to_be_visible(timeout=10_000)
    expect(login.panel).to_be_hidden()

    print(f"\n{CYAN}› [2] Navigate to Bill Pay{RESET}")
    print(f"{DIM}    ↳ Expected: The Bill Pay page loads successfully.{RESET}")
    menu.go_to_bill_pay()
    expect(bill_pay.heading).to_be_visible()
    expect(bill_pay.form).to_be_visible()

    print(f"\n{CYAN}› [3] Enter valid payee name and address information{RESET}")
    print(f"{DIM}    ↳ Expected: Payee name, address, and required phone number are entered.{RESET}")
    bill_pay.fill_payee_details(f"TC42 Utilities {variation}", Contact())

    print(f"\n{CYAN}› [4] Enter valid payee account information{RESET}")
    print(f"{DIM}    ↳ Expected: Both payee account fields contain the same numeric value.{RESET}")
    payee_account = "123456789"
    bill_pay.enter_payee_account(payee_account)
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
    bill_pay.enter_amount(amount)
    expect(bill_pay.amount).to_have_value(amount)

    print(f"\n{CYAN}› [7] Submit the bill payment{RESET}")
    print(f"{DIM}    ↳ Expected: The application validates the payment amount.{RESET}")
    bill_pay.submit()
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
    expect(bill_pay.amount_feedback).to_be_visible()
    expect(
        bill_pay.amount_feedback, f"Wrong amount feedback for the {variation} amount {amount!r}."
    ).to_have_text(expected_feedback)

    print(f"\n{CYAN}› [10] Verify the customer can correct the input{RESET}")
    print(f"{DIM}    ↳ Expected: Bill Pay remains usable and the amount can be changed to 25.00.{RESET}")
    expect(page).to_have_url(page_url(base_url, bill_pay.path))
    expect(bill_pay.form).to_be_visible()
    expect(bill_pay.amount).to_be_editable()
    bill_pay.enter_amount("25.00")
    expect(bill_pay.amount).to_have_value("25.00")
    # Check correction without sending a valid payment as part of this negative test.
    expect(bill_pay.send_payment).to_be_enabled()

    print_pass(f"{variation} amount rejected; balance and history unchanged.")
