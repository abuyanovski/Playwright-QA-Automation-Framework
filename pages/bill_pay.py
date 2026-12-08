import re

from playwright.sync_api import Page, expect

from data.customer import Contact


class BillPayPage:
    path = "billpay.htm"

    def __init__(self, page: Page):
        self.heading = page.get_by_role("heading", name="Bill Payment Service", exact=True)
        self.form = page.locator("#billpayForm")
        self.payee_account = self.form.locator('input[name="payee.accountNumber"]')
        self.verify_account = self.form.locator('input[name="verifyAccount"]')
        self.source = self.form.locator('select[name="fromAccountId"]')
        self.amount = self.form.locator('input[name="amount"]')
        self.send_payment = self.form.get_by_role("button", name="Send Payment", exact=True)
        self.confirmation = page.locator("#billpayResult")
        self.empty_amount = page.locator("#validationModel-amount-empty")
        self.invalid_amount = page.locator("#validationModel-amount-invalid")
        # Whichever amount message is showing: browser validation or a server error.
        self.amount_feedback = (
            self.empty_amount.or_(self.invalid_amount)
            .or_(page.locator("#billpayError .error"))
            .filter(visible=True)
        )
        self.outcome = (
            self.empty_amount.or_(self.invalid_amount)
            .or_(self.confirmation).or_(page.locator("#billpayError"))
            .filter(visible=True)
        )

    def fill_payee_details(self, name: str, contact: Contact) -> None:
        fields = {
            "payee.name": name,
            "payee.address.street": contact.street,
            "payee.address.city": contact.city,
            "payee.address.state": contact.state,
            "payee.address.zipCode": contact.zip_code,
            "payee.phoneNumber": contact.phone,
        }
        for field_name, value in fields.items():
            field = self.form.locator(f'input[name="{field_name}"]')
            field.fill(value)
            expect(field).to_have_value(value)

    def select_first_source(self) -> str:
        option = self.source.locator("option").first
        expect(option).to_have_text(re.compile(r"^\d+$"))
        account_id = option.inner_text().strip()
        self.source.select_option(value=account_id)
        return account_id
