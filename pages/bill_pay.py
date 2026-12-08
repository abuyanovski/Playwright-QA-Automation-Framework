import re

from playwright.sync_api import Page, expect

from data.customer import Contact


class BillPayPage:
    """Bill Payment Service form, its validation messages, and its two result panels."""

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
        # Any visible response to Send Payment. Waiting for this first keeps
        # "confirmation is hidden" from passing before the app has answered.
        self.outcome = (
            self.empty_amount.or_(self.invalid_amount)
            .or_(self.confirmation).or_(page.locator("#billpayError"))
            .filter(visible=True)
        )

    def fill_payee_details(self, name: str, contact: Contact) -> None:
        """Fill each payee field and confirm it holds the value before moving on."""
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

    def enter_payee_account(self, account_number: str) -> None:
        """The form asks for the payee account twice, so fill both fields."""
        self.payee_account.fill(account_number)
        self.verify_account.fill(account_number)

    def select_first_source(self) -> str:
        """Choose the first source account and return its number.

        The list fills in from an API call, so wait for a real account number first.
        """
        option = self.source.locator("option").first
        expect(option).to_have_text(re.compile(r"^\d+$"))
        account_id = option.inner_text().strip()
        self.source.select_option(value=account_id)
        return account_id

    def enter_amount(self, amount: str) -> None:
        self.amount.fill(amount)

    def submit(self) -> None:
        self.send_payment.click()
