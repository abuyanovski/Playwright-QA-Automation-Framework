"""Set up ParaBank customers over HTTP so UI tests start from a known state."""
import re

from playwright.sync_api import APIRequestContext

from api.rate_limit import send_with_retry
from data.customer import Credentials, Customer


REGISTERED = "Your account was created successfully."
CUSTOMER_ID = re.compile(r"services_proxy/bank/customers/(\d+)/accounts")
# Spring renders each rejected registration field as <span ... class="error">message</span>.
FORM_ERROR = re.compile(r'class="error">([^<]+)<')


def register_customer(request: APIRequestContext, customer: Customer, credentials: Credentials) -> None:
    """Submit ParaBank's registration form. Success also signs this request context in."""
    # Field names match the Spring form paths in ParaBank's register.jsp.
    form = {
        "customer.firstName": customer.first_name,
        "customer.lastName": customer.last_name,
        "customer.address.street": customer.contact.street,
        "customer.address.city": customer.contact.city,
        "customer.address.state": customer.contact.state,
        "customer.address.zipCode": customer.contact.zip_code,
        "customer.phoneNumber": customer.contact.phone,
        "customer.ssn": customer.ssn,
        "customer.username": credentials.username,
        "customer.password": credentials.password,
        "repeatedPassword": credentials.password,
    }

    # RegisterCustomerController keeps the form in the session (@SessionAttributes),
    # so open it first, as a browser would. Posting without it returns HTTP 500.
    form_page = send_with_retry(request.get, "register.htm")
    assert form_page.ok, f"Could not open the registration form: HTTP {form_page.status}."
    response = send_with_retry(request.post, "register.htm", form=form)

    # ParaBank answers HTTP 200 even when it shows the form again with errors,
    # so the success message is the real signal. Report the app's own reason.
    html = response.text()
    reason = " ".join(FORM_ERROR.findall(html)) or "No error message was shown."
    assert response.ok and REGISTERED in html, (
        f"Could not register customer {credentials.username} (HTTP {response.status}). {reason}"
    )


def read_customer_id(request: APIRequestContext) -> int:
    """The Open Account page embeds the signed-in customer's ID in its script."""
    response = send_with_retry(request.get, "openaccount.htm")
    assert response.ok, f"Could not load Open New Account: HTTP {response.status}."
    match = CUSTOMER_ID.search(response.text())
    assert match, "Open New Account did not include a customer ID. Is this session signed in?"
    return int(match.group(1))
