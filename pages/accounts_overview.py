import re
from decimal import Decimal

from playwright.sync_api import Locator, Page, expect


class AccountsOverviewPage:
    """Accounts Overview: one row per account, then a total row."""

    path = "overview.htm"

    def __init__(self, page: Page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Accounts Overview", exact=True)
        self.table = page.locator("#accountTable")
        # The total row has no account link.
        self.rows = self.table.locator("tbody tr").filter(has=page.get_by_role("link"))

    def account_link_at(self, index: int) -> Locator:
        return self.rows.nth(index).get_by_role("link")

    def row_for(self, account_id: str) -> Locator:
        return self.rows.filter(has=self.page.get_by_role("link", name=account_id, exact=True))

    def open_details(self, account_id: str) -> None:
        self.row_for(account_id).get_by_role("link", name=account_id, exact=True).click()

    # Account columns: Account, Balance, Available Amount.
    def balance_cell(self, account_id: str) -> Locator:
        return self.row_for(account_id).get_by_role("cell").nth(1)

    @staticmethod
    def _read_money(cell: Locator) -> Decimal:
        # Waiting for a full money value also waits for the table's API data to load.
        # The pattern accepts both negative formats, -$10.00 and $-10.00.
        expect(cell).to_have_text(re.compile(r"^(?:-\$|\$-?)[\d,]+\.\d{2}$"))
        return Decimal(cell.inner_text().strip().replace("$", "").replace(",", ""))

    def balance_for(self, account_id: str) -> Decimal:
        return self._read_money(self.balance_cell(account_id))

    def available_for(self, account_id: str) -> Decimal:
        return self._read_money(self.row_for(account_id).get_by_role("cell").nth(2))
