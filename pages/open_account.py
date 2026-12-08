from playwright.sync_api import Page


class OpenAccountPage:
    """Open New Account form and its confirmation."""

    def __init__(self, page: Page):
        self.panel = page.locator("#rightPanel")
        self.heading = self.panel.get_by_role("heading", name="Open New Account", exact=True)
        self.account_type = self.panel.locator("#type")
        self.selected_type = self.account_type.locator("option:checked")
        self.funding_account = self.panel.locator("#fromAccountId")
        self.submit_button = self.panel.get_by_role("button", name="Open New Account", exact=True)
        self.confirmation = self.panel.get_by_role("heading", name="Account Opened!", exact=True)
        self.new_account = self.panel.locator("#newAccountId")

    def choose_type(self, account_type: str) -> None:
        """Choose by the label shown in the list, such as SAVINGS."""
        self.account_type.select_option(label=account_type)

    def choose_funding_account(self, account_id: str) -> None:
        self.funding_account.select_option(label=account_id)

    def submit(self) -> None:
        self.submit_button.click()

    def open_new_account_details(self) -> None:
        """The new account number on the confirmation links to its details."""
        self.new_account.click()
