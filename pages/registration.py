from playwright.sync_api import Page

from data.customer import Customer


class RegistrationPage:
    """Customer registration form."""

    path = "register.htm"

    def __init__(self, page: Page):
        self.panel = page.locator("#rightPanel")
        self.username = self.panel.locator('[name="customer.username"]')
        self.password = self.panel.locator('[name="customer.password"]')
        self.confirm_password = self.panel.locator('[name="repeatedPassword"]')
        self.register_button = self.panel.get_by_role("button", name="Register", exact=True)

    def fill_customer_details(self, customer: Customer) -> None:
        """Fill the profile fields. TC-44 enters the username and passwords as separate steps."""
        fields = {
            "firstName": customer.first_name,
            "lastName": customer.last_name,
            "address.street": customer.contact.street,
            "address.city": customer.contact.city,
            "address.state": customer.contact.state,
            "address.zipCode": customer.contact.zip_code,
            "phoneNumber": customer.contact.phone,
            "ssn": customer.ssn,
        }
        for name, value in fields.items():
            self.panel.locator(f'[name="customer.{name}"]').fill(value)

    def enter_username(self, username: str) -> None:
        self.username.fill(username)

    def enter_password(self, password: str) -> None:
        self.password.fill(password)

    def repeat_password(self, password: str) -> None:
        self.confirm_password.fill(password)

    def submit(self) -> None:
        self.register_button.click()
