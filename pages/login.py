from playwright.sync_api import Page, expect

from fixtures.customer import Credentials


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.logo = page.get_by_role("img", name="ParaBank")
        self.panel = page.locator("#loginPanel")
        self.username = self.panel.locator('input[name="username"]')
        self.password = self.panel.locator('input[name="password"]')
        self.login_button = self.panel.get_by_role("button", name="Log In", exact=True)
        self.register = self.panel.get_by_role("link", name="Register", exact=True)
        self.error_message = page.locator("#rightPanel .error")

    def open(self) -> None:
        self.page.goto("index.htm")

    def submit(self) -> None:
        self.login_button.click()

    def sign_in(self, credentials: Credentials) -> None:
        self.open()
        expect(self.logo).to_be_visible()
        self.username.fill(credentials.username)
        self.password.fill(credentials.password)
        self.submit()
