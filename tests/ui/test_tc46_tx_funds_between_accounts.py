import re
from decimal import Decimal

import pytest
from playwright.sync_api import Page, expect

from data.customer import Credentials
from pages.account_details import AccountDetailsPage
from pages.account_services import AccountServicesMenu
from pages.accounts_overview import AccountsOverviewPage
from pages.login import LoginPage
from pages.transfer_funds import TransferFundsPage


# Terminal colors. RESET returns the text to its normal appearance.
BLUE = "\033[1;34m"
CYAN = "\033[36m"
DIM = "\033[2m"
GREEN = "\033[1;32m"
RESET = "\033[0m"


@pytest.mark.usefixtures("second_account")
def test_tc46_tx_funds_between_accounts(page: Page, credentials: Credentials) -> None:
    """Transfer $25 between two existing accounts and verify balances and activity.

    The second_account fixture gives the new customer a savings account, funded
    from the first account, so both transfer accounts exist before the test starts.
    """
    login = LoginPage(page)
    menu = AccountServicesMenu(page)
    overview = AccountsOverviewPage(page)
    details = AccountDetailsPage(page)
    transfer = TransferFundsPage(page)

    transfer_amount = Decimal("25.00")
    amount_text = f"{transfer_amount:.2f}"

    print(f"\n{BLUE}=================================================={RESET}")
    print(f"{BLUE}        ◆ TC-46: TRANSFER FUNDS BETWEEN ACCOUNTS{RESET}")
    print(f"{BLUE}=================================================={RESET}")

    print(f"\n{CYAN}› Setup: Log in as the new customer{RESET}")
    print(f"{DIM}    ↳ Expected: Account services and Log Out are visible.{RESET}")
    login.sign_in(credentials)
    expect(menu.logout).to_be_visible()
    expect(login.panel).to_be_hidden()

    print(f"\n{CYAN}› [1] Navigate to Accounts Overview{RESET}")
    print(f"{DIM}    ↳ Expected: Both the source and destination accounts are displayed.{RESET}")
    menu.overview.click()
    expect(overview.heading).to_be_visible()
    # Exclude the total row and wait for two account numbers to load.
    expect(overview.account_link_at(0)).to_have_text(re.compile(r"^\d+$"))
    expect(
        overview.account_link_at(1),
        "TC-46 requires two accounts; the second_account fixture should have opened one.",
    ).to_have_text(re.compile(r"^\d+$"))
    source_account = overview.account_link_at(0).inner_text().strip()
    destination_account = overview.account_link_at(1).inner_text().strip()
    assert source_account != destination_account, "The transfer requires two different accounts."

    print(f"\n{CYAN}› [2] Record the current balances of both accounts{RESET}")
    print(f"{DIM}    ↳ Expected: Starting balances are available for comparison.{RESET}")
    source_starting_balance = overview.balance_for(source_account)
    destination_starting_balance = overview.balance_for(destination_account)
    source_available = overview.available_for(source_account)
    assert source_available >= transfer_amount, (
        f"Source account {source_account} needs at least ${amount_text} available; "
        f"only ${source_available:.2f} is available."
    )
    print(f"{DIM}    ↳ Source {source_account}: ${source_starting_balance:.2f}{RESET}")
    print(f"{DIM}    ↳ Destination {destination_account}: ${destination_starting_balance:.2f}{RESET}")

    # Save existing transaction links so an older $25 transfer cannot satisfy step 12.
    print(f"{DIM}    ↳ Record the source account's existing transactions for comparison.{RESET}")
    details.open_with_history(overview, source_account)
    existing_transaction_links = {
        link.get_attribute("href")
        for link in details.transaction_links.all()
    }

    print(f"\n{CYAN}› [3] Click Transfer Funds from the account services menu{RESET}")
    print(f"{DIM}    ↳ Expected: The Transfer Funds page is displayed.{RESET}")
    menu.transfer.click()
    expect(transfer.heading).to_be_visible()

    print(f"\n{CYAN}› [4] Enter a valid transfer amount{RESET}")
    print(f"{DIM}    ↳ Expected: ${amount_text} is entered successfully.{RESET}")
    transfer.amount.fill(amount_text)
    expect(transfer.amount).to_have_value(amount_text)

    print(f"\n{CYAN}› [5] Select the source account in the From dropdown{RESET}")
    print(f"{DIM}    ↳ Expected: Source account {source_account} is selected.{RESET}")
    transfer.source.select_option(value=source_account)
    expect(transfer.source).to_have_value(source_account)

    print(f"\n{CYAN}› [6] Select the destination account in the To dropdown{RESET}")
    print(f"{DIM}    ↳ Expected: Destination account {destination_account} is selected.{RESET}")
    transfer.destination.select_option(value=destination_account)
    expect(transfer.destination).to_have_value(destination_account)

    print(f"\n{CYAN}› [7] Click Transfer{RESET}")
    print(f"{DIM}    ↳ Expected: The transfer request is submitted.{RESET}")
    transfer.submit.click()

    print(f"\n{CYAN}› [8] Verify the transfer confirmation{RESET}")
    print(f"{DIM}    ↳ Expected: Success confirms the amount and both account numbers.{RESET}")
    expect(transfer.confirmation).to_be_visible()
    expect(transfer.amount_result).to_have_text(f"${amount_text}")
    expect(transfer.source_result).to_have_text(source_account)
    expect(transfer.destination_result).to_have_text(destination_account)
    expect(transfer.error).to_be_hidden()

    print(f"\n{CYAN}› [9] Return to Accounts Overview{RESET}")
    print(f"{DIM}    ↳ Expected: Both accounts are displayed with updated balances.{RESET}")
    menu.overview.click()
    expect(overview.heading).to_be_visible()
    expect(overview.row_for(source_account)).to_be_visible()
    expect(overview.row_for(destination_account)).to_be_visible()

    print(f"\n{CYAN}› [10] Verify the source-account balance{RESET}")
    print(f"{DIM}    ↳ Expected: The source balance decreased by exactly ${amount_text}.{RESET}")
    source_ending_balance = overview.balance_for(source_account)
    expected_source_balance = source_starting_balance - transfer_amount
    assert source_ending_balance == expected_source_balance, (
        f"Source account {source_account}: expected ${expected_source_balance:.2f}, "
        f"but found ${source_ending_balance:.2f}."
    )
    print(f"{DIM}    ↳ Source {source_account}: ${source_ending_balance:.2f}{RESET}")

    print(f"\n{CYAN}› [11] Verify the destination-account balance{RESET}")
    print(f"{DIM}    ↳ Expected: The destination balance increased by exactly ${amount_text}.{RESET}")
    destination_ending_balance = overview.balance_for(destination_account)
    expected_destination_balance = destination_starting_balance + transfer_amount
    assert destination_ending_balance == expected_destination_balance, (
        f"Destination account {destination_account}: expected ${expected_destination_balance:.2f}, "
        f"but found ${destination_ending_balance:.2f}."
    )
    print(f"{DIM}    ↳ Destination {destination_account}: ${destination_ending_balance:.2f}{RESET}")

    print(f"\n{CYAN}› [12] Open the source account activity{RESET}")
    print(f"{DIM}    ↳ Expected: A new transfer debit for ${amount_text} is visible.{RESET}")
    overview.open_details(source_account)
    expect(details.activity).to_be_visible()
    expect(details.account_id).to_have_text(source_account)
    expect(details.transactions).to_have_count(len(existing_transaction_links) + 1)
    new_transaction_links = [
        link for link in details.transaction_links.all()
        if link.get_attribute("href") not in existing_transaction_links
    ]
    assert len(new_transaction_links) == 1, "Expected exactly one new source transaction."
    new_transaction_link = new_transaction_links[0]
    expect(new_transaction_link).to_have_text("Funds Transfer Sent")
    expect(new_transaction_link).to_be_visible()
    new_transaction_href = new_transaction_link.get_attribute("href")
    assert new_transaction_href, "The new transaction must have a details link."
    expect(details.debit_for(new_transaction_href)).to_have_text(f"${amount_text}")
    expect(details.credit_for(new_transaction_href)).to_be_empty()

    print(f"\n{GREEN}--------------------------------------------------{RESET}")
    print(f"{GREEN}✓ PASS: Transfer confirmation, balances, and new source debit verified.{RESET}")
    print(f"{GREEN}--------------------------------------------------{RESET}")
