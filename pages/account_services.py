from playwright.sync_api import Page


class AccountServicesMenu:
    """Account Services links in the left panel, shown on every page after login.

    Tests treat a visible Log Out link as the sign that a customer is logged in.
    """

    def __init__(self, page: Page):
        self.panel = page.locator("#leftPanel")
        self.overview = self.panel.get_by_role("link", name="Accounts Overview", exact=True)
        self.open_account = self.panel.get_by_role("link", name="Open New Account", exact=True)
        self.transfer = self.panel.get_by_role("link", name="Transfer Funds", exact=True)
        self.bill_pay = self.panel.get_by_role("link", name="Bill Pay", exact=True)
        self.logout = self.panel.get_by_role("link", name="Log Out", exact=True)

    def go_to_overview(self) -> None:
        self.overview.click()

    def go_to_open_new_account(self) -> None:
        self.open_account.click()

    def go_to_transfer(self) -> None:
        self.transfer.click()

    def go_to_bill_pay(self) -> None:
        self.bill_pay.click()
