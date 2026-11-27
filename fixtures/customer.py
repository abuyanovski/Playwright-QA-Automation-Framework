"""Synthetic ParaBank data and the credential file shared by ordered test runs."""
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from secrets import token_hex
from tempfile import NamedTemporaryFile
from uuid import uuid4


ACTIVE_USER_FILE = Path(__file__).resolve().parents[1] / "data" / "active_user.json"


@dataclass(frozen=True)
class Credentials:
    username: str
    password: str = field(repr=False)


@dataclass(frozen=True)
class Contact:
    street: str = "123 Test Street"
    city: str = "Seattle"
    state: str = "WA"
    zip_code: str = "98101"
    phone: str = "2065551234"


@dataclass(frozen=True)
class Customer:
    first_name: str = "Anton"
    last_name: str = "Tester"
    ssn: str = "123456789"
    contact: Contact = Contact()


def new_credentials() -> Credentials:
    return Credentials(username=f"qa{uuid4().hex[:12]}", password=token_hex(8))


def read_credentials(path: Path = ACTIVE_USER_FILE) -> Credentials:
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
        username, password = values["username"], values["password"]
        if not all(isinstance(value, str) and value for value in (username, password)):
            raise ValueError("Empty or invalid credential fields")
    except (FileNotFoundError, ValueError, TypeError, KeyError):
        raise ValueError(
            f"Missing or invalid demo credentials at {path}. Run TC-44 to register a customer."
        ) from None
    return Credentials(username, password)


def save_credentials(credentials: Credentials, path: Path = ACTIVE_USER_FILE) -> None:
    # Replace the old file only after the new JSON has been written successfully.
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8")
    temporary = Path(stream.name)
    try:
        with stream:
            json.dump(asdict(credentials), stream, indent=4)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
