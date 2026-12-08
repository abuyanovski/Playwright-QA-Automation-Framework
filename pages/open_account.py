from playwright.sync_api import Page


class OpenAccountPage:
    """Open New Account form and its confirmation."""

    def __init__(self, page: Page):
        self.panel = page.locator("#rightPanel")
        self.heading = self.panel.get_by_role("heading", name="Open New Account", exact=True)
        self.account_type = self.panel.locator("#type")
        self.selected_type = self.account_type.locator("option:checked")
        self.funding_account = self.panel.locator("#fromAccountId")
        self.submit = self.panel.get_by_role("button", name="Open New Account", exact=True)
        self.confirmation = self.panel.get_by_role("heading", name="Account Opened!", exact=True)
        self.new_account = self.panel.locator("#newAccountId")
