"""Synthetic ParaBank customer data shared by page objects, API helpers, and fixtures."""
from dataclasses import dataclass, field
from secrets import token_hex
from uuid import uuid4


@dataclass(frozen=True)
class Credentials:
    # repr=False keeps the password out of pytest's failure output.
    username: str
    password: str = field(repr=False)


@dataclass(frozen=True)
class Contact:
    street: str = "123 Test Street"
    city: str = "Seattle"
    state: str = "WA"
    zip_code: str = "98101"
    phone: str = "2065551234"


# Profile values are fixed sample data; only the credentials change per test.
@dataclass(frozen=True)
class Customer:
    first_name: str = "Anton"
    last_name: str = "Tester"
    ssn: str = "123456789"
    contact: Contact = Contact()


def new_credentials() -> Credentials:
    """A unique username avoids conflicts with customers created by earlier runs."""
    return Credentials(username=f"qa{uuid4().hex[:12]}", password=token_hex(8))
