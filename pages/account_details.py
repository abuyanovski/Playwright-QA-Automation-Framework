import re

from playwright.sync_api import Locator, Page, expect

from api.accounts import parse_transactions
from pages.accounts_overview import AccountsOverviewPage


class AccountDetailsPage:
    def __init__(self, page: Page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Account Details", exact=True)
        self.activity = page.get_by_role("heading", name="Account Activity", exact=True)
        self.account_id = page.locator("#accountId")
        self.account_type = page.locator("#accountType")
        self.transactions = page.locator("#transactionTable tbody tr")
        self.transaction_links = self.transactions.get_by_role("link")

    def open_with_history(self, overview: AccountsOverviewPage, account_id: str) -> None:
        """Wait for the exact number of activity rows, including an empty history."""
        activity_url = re.compile(rf"/accounts/{re.escape(account_id)}/transactions/month/All/type/All$")
        with self.page.expect_response(activity_url) as activity:
            overview.open_details(account_id)
        response = activity.value
        assert response.ok, f"Source account activity failed to load: HTTP {response.status}."
        expect(self.account_id).to_have_text(account_id)
        expect(self.transactions).to_have_count(len(parse_transactions(response.text())))

    def transaction_row(self, href: str) -> Locator:
        return self.transactions.filter(has=self.page.locator(f'a[href="{href}"]'))

    def debit_for(self, href: str) -> Locator:
        return self.transaction_row(href).get_by_role("cell").nth(2)

    def credit_for(self, href: str) -> Locator:
        return self.transaction_row(href).get_by_role("cell").nth(3)
