from playwright.sync_api import Page

from fixtures.customer import Customer


class RegistrationPage:
    path = "register.htm"

    def __init__(self, page: Page):
        self.panel = page.locator("#rightPanel")
        self.username = self.panel.locator('[name="customer.username"]')
        self.password = self.panel.locator('[name="customer.password"]')
        self.confirm_password = self.panel.locator('[name="repeatedPassword"]')
        self.register = self.panel.get_by_role("button", name="Register", exact=True)

    def fill_customer_details(self, customer: Customer) -> None:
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
