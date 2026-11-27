from playwright.sync_api import Page


class AccountServicesMenu:
    def __init__(self, page: Page):
        self.panel = page.locator("#leftPanel")
        self.overview = self.panel.get_by_role("link", name="Accounts Overview", exact=True)
        self.open_account = self.panel.get_by_role("link", name="Open New Account", exact=True)
        self.transfer = self.panel.get_by_role("link", name="Transfer Funds", exact=True)
        self.bill_pay = self.panel.get_by_role("link", name="Bill Pay", exact=True)
        self.logout = self.panel.get_by_role("link", name="Log Out", exact=True)
