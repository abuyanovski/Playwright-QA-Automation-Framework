import sys


# Make the per-test customer fixtures in fixtures/customer.py available to every test.
pytest_plugins = ["fixtures.customer"]

# On Windows, output redirected to a file (pytest -s > run.log) uses a legacy
# code page that has no ◆ or ✓, so every test failed at its first print.
# Linux CI and Windows terminals already write UTF-8, so nothing changes there.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
