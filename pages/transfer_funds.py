from playwright.sync_api import Page


class TransferFundsPage:
    """Transfer Funds form and its confirmation."""

    def __init__(self, page: Page):
        self.heading = page.get_by_role("heading", name="Transfer Funds", exact=True)
        self.amount = page.locator("#amount")
        self.source = page.locator("#fromAccountId")
        self.destination = page.locator("#toAccountId")
        self.submit = page.get_by_role("button", name="Transfer", exact=True)
        self.confirmation = page.get_by_role("heading", name="Transfer Complete!", exact=True)
        self.amount_result = page.locator("#amountResult")
        self.source_result = page.locator("#fromAccountIdResult")
        self.destination_result = page.locator("#toAccountIdResult")
        # Shown in place of the confirmation when ParaBank rejects a transfer.
        self.error = page.locator("#showError")
