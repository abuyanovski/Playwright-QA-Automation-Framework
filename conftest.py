from pathlib import Path

import pytest

from fixtures.customer import ACTIVE_USER_FILE, Credentials, read_credentials


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--credentials-file", type=Path, default=ACTIVE_USER_FILE,
        help="Demo credential file shared by registration and its dependent tests.",
    )


@pytest.fixture
def credentials_file(pytestconfig: pytest.Config) -> Path:
    return pytestconfig.getoption("--credentials-file")


@pytest.fixture
def credentials(credentials_file: Path) -> Credentials:
    return read_credentials(credentials_file)
