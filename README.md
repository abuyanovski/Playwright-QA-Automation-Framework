# Playwright QA Automation Framework

![Python 3.12](https://cdn.jsdelivr.net/gh/abuyanovski/Playwright-QA-Automation-Framework@main/docs/badges/python.svg)
![Playwright 1.62](https://cdn.jsdelivr.net/gh/abuyanovski/Playwright-QA-Automation-Framework@main/docs/badges/playwright.svg)
![pytest 9.1](https://cdn.jsdelivr.net/gh/abuyanovski/Playwright-QA-Automation-Framework@main/docs/badges/pytest.svg)
![GitHub Actions CI](https://cdn.jsdelivr.net/gh/abuyanovski/Playwright-QA-Automation-Framework@main/docs/badges/github-actions.svg)
[![December 8 CI: 6 passed, 4 known defects](https://cdn.jsdelivr.net/gh/abuyanovski/Playwright-QA-Automation-Framework@main/docs/badges/ci-result.svg)](#verification-results)

A QA automation portfolio built with Python, Playwright, and pytest against the public ParaBank demo. Coverage includes registration, login, invalid bill-payment amounts, savings-account creation, and transfers.

Six UI test functions produce ten pytest cases, and all six use page objects. The tests found four ParaBank behaviors that they are written to reject: an invalid login opened a signed-in session, zero and negative bill payments were confirmed, and a `25abc` amount produced a generic server error. These are recorded as [known defects](docs/known-defects.md) and marked as expected failures (`xfail`), so CI fails only on new problems. The [latest CI run on `main`](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126581537), on December 8, 2026, produced 6 passed, 3 expected failures, and 1 unexpected pass, because ParaBank rejected the invalid login in that run. [Verification results](#verification-results)

## AI Transparency

This project was built with AI assistance.

AI supported parts of the development process, including implementation, refactoring, debugging, documentation, and iteration. Project direction, framework design, test coverage decisions, review, and final validation were all handled by the repository owner.

Any AI-generated output was reviewed, adjusted, and validated before being accepted. Final responsibility for the code, documentation, and test behavior remains with the repository owner.

## Current Tests

| Test case | File | What it checks |
| --- | --- | --- |
| TC-44: Account creation | [test_tc44_new_user_account_creation.py](tests/ui/test_tc44_new_user_account_creation.py) | Registers a unique customer through the UI and checks registration confirmation and account navigation. |
| TC-39: Valid login | [test_tc39_valid_login.py](tests/ui/test_tc39_valid_login.py) | Logs in as a newly registered customer and checks authenticated navigation, no visible login error, the Accounts Overview URL, and the account table. |
| TC-40: Invalid login | [test_tc40_invalid_login.py](tests/ui/test_tc40_invalid_login.py) | Adds `_invalid` to a new customer's username and password, submits them, and checks that login is rejected, an error is visible, and account information is hidden. |
| TC-42: Invalid bill-payment amounts | [test_tc42_val_billpay_invalid_amount.py](tests/ui/test_tc42_val_billpay_invalid_amount.py) | Automates empty, zero, negative, nonnumeric, and mixed (`25abc`) amounts; checks rejection, feedback, unchanged balance and transaction history, and editable input. |
| TC-45: Open savings account | [test_tc45_open_new_savings.py](tests/ui/test_tc45_open_new_savings.py) | Opens a savings account using an existing funding account and checks confirmation, a different account number, and SAVINGS account details. |
| TC-46: Transfer funds | [test_tc46_tx_funds_between_accounts.py](tests/ui/test_tc46_tx_funds_between_accounts.py) | Transfers $25, checks confirmation and exact changes to both balances, and verifies one new source-account debit. |

Each login test currently uses one credential combination; additional login variations and missing-field cases are not automated yet. TC-42's five amount variations are automated. Each states its expected feedback in the test parameters and receives a separate pytest result.

TC-42 uses authenticated API reads to compare balances and transaction IDs without leaving the payment form. A zero-dollar payment can create a transaction without changing the balance. The `25abc` case targets the page's `parseFloat` check, which reads the value as 25 and sends it to the server. In a [December 8, 2026 CI run](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/47956114005), ParaBank did not process the payment, but it showed "An internal error has occurred and has been logged." instead of amount feedback, as its source suggested. TC-46 uses Decimal for money calculations and compares transaction links so an older transfer cannot satisfy its final assertion. These checks support the UI scenarios; standalone API and integration suites remain planned.

## Verification Results

**December 8, 2026 · Known-defect markers.** The four failing cases now have `xfail` markers that name their [defect IDs](docs/known-defects.md). Each marker matches the failure message of one assertion, so any other failure still fails the run.

| Run | Markers | Result |
| --- | --- | --- |
| Local, headless on Windows (Python 3.14.10) | On | 6 passed, 3 xfailed, 1 xpassed |
| Local, the four marked cases only | Off (`--runxfail`) | 1 passed, 3 failed |
| [Pull request CI](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126163866) | On | 6 passed, 3 xfailed, 1 xpassed |
| [CI on `main`](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126581537) | On | 6 passed, 3 xfailed, 1 xpassed |
| [Manual CI](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126933952) | Off (`--runxfail`) | 5 passed, 4 failed, 1 error |

- **Expected failures:** the zero, negative, and `25abc` TC-42 cases failed on their known defects in every run with the markers on. With the markers off, the zero and `25abc` cases failed on their defects again.
- **TC-40 passed in every run:** ParaBank rejected the incorrect credentials, as it did on November 16. In CI, TC-40 had failed in all five earlier full-suite runs that day. Its marker is not strict, so the unexpected pass (`XPASS`) does not fail the run.
- **Account effects vary:** in the local run with the markers off, the zero and negative payments each created a transaction, and the negative payment raised the balance from $515.50 to $540.50. In the manual CI run, the zero payment created a transaction and left the balance unchanged. In the earlier December 8 CI run, neither payment changed the account.
- **Rate limit in the manual run:** it started right after the pull request and `main` runs, and the demo answered HTTP 429. The negative case submitted its payment, but ParaBank refused the account read after it, so its result is unknown. The nonnumeric case reported a setup error when registration was refused. Both messages named the limit. The retry waits stretched the test step to 5 minutes 35 seconds.
- **TC-44 failed once:** in the manual run, ParaBank answered the registration form with an empty form and "First name is required." TC-44 passed in every other full-suite run that day. The cause is not known yet; the run's artifact has its trace.
- **Evidence:** failed cases kept a trace and screenshot; the manual run's `test-results` artifact has 11 files (5.5 MB). Runs with the markers on had no failed cases, so their artifact holds only the JUnit report.

**December 8, 2026 · Per-test customers and stricter checks.** Each test now registers its own customer. The [last CI run on `main` before the markers](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/47958615884) collected ten cases and produced **6 passed, 4 failed**:

- **Passed:** TC-39, TC-44, TC-45, TC-46, and the empty and nonnumeric TC-42 cases.
- **TC-40 failed:** after incorrect credentials were submitted, no login error appeared and the page showed a signed-in customer. See [Known ParaBank Defects](#known-parabank-defects).
- **TC-42 zero and negative failed:** ParaBank showed a payment confirmation for `0.00` and `-25.00`. In this run the balance stayed at $515.50 and no transaction was recorded. On November 16, the same amounts created transactions, and the negative payment raised the balance.
- **TC-42 `25abc` failed:** ParaBank did not process the payment, but it showed "An internal error has occurred and has been logged." instead of amount feedback.

The same four cases failed in all five full-suite CI runs that day once the registration fixes and stricter assertions were combined. The assertions stay strict; the `xfail` markers added afterward change how CI reports these four failures, not what the tests check.

**November 27, 2026 · POM migration.** Discovery collected nine cases. Headless Chromium passed registration, valid login, savings creation, transfer, and the empty and nonnumeric Bill Pay cases on the public demo. Registration and the dependent tests used a separate credential file.

The invalid-login case and the zero and negative Bill Pay cases passed against a local fixture that returned the expected rejections and fixed account data. These three results verify the migrated test logic. Their latest full-suite live baseline is the November 16 run below.

On November 16, 2026, discovery collected nine cases. A headless Chromium run using the repository virtual environment (Python 3.14.10, pytest 9.1.1) produced **7 passed, 2 failed** across registration and the dependent tests:

- **Passed:** TC-44, TC-39, TC-45, TC-46, TC-40, and the empty/nonnumeric TC-42 cases.
- **TC-42 zero amount failed:** ParaBank displayed a success confirmation for `0.00` and created a transaction while the balance stayed at $390.50.
- **TC-42 negative amount failed:** ParaBank displayed a success confirmation for `-25.00`, created a transaction, and increased the selected account balance from $125.00 to $150.00.

Both failures occurred at the assertion requiring payment confirmation to be hidden. The tests recorded the balance and transaction changes before asserting, so the diagnostics also show the account effects. Rejection assertions remained strict; in that run, the failures were not skipped or marked as expected failures.

See the [dated validation record](docs/validation-2026-11-16.md) for commands, per-case results, and evidence locations. These observations describe that run of a shared demo, not a guarantee of its future state.

### Known ParaBank Defects

Each defect has an ID that its `xfail` marker names. [docs/known-defects.md](docs/known-defects.md) has the expected and actual results, run history, and how the markers work.

| ID | Defect | Affected case | First seen |
| --- | --- | --- | --- |
| PB-001 | Invalid login opened another customer's account | TC-40 | October 7, 2026 CI |
| PB-002 | Bill Pay confirms zero and negative amounts | TC-42 `zero`, `negative` | November 16, 2026 local run |
| PB-003 | Bill Pay shows a server error instead of amount feedback for `25abc` | TC-42 `mixed` | December 8, 2026 CI |

PB-001 is the most serious: in a December 8 CI run, incorrect credentials opened a session showing another customer's name, account numbers, and balances. TC-40 has also passed in some runs, so its marker is not strict.

## Project Structure

```text
.github/
    workflows/
        playwright-tests.yml           GitHub Actions UI test workflow
api/
    accounts.py                         Account reads and account opening
    customers.py                        Customer registration over HTTP
    rate_limit.py                       Waits and retries requests refused with HTTP 429
data/customer.py                        Synthetic customer data and generated credentials
docs/
    badges/                            README badge images
    README.md                          Documentation index
    known-defects.md                   Defect IDs used by the xfail markers
    test-cases.md                      Current and planned coverage
    test-strategy.md                    Current approach and future scope
    validation-2026-11-16.md            Recorded local execution and defects
    defect-report-example.md            Illustrative report template
fixtures/customer.py                    Per-test customer and second-account fixtures
pages/                                  Page objects, account menu, and URL matching
tests/
    ui/
        AGENTS.md                      Preferred console output style
        test_tc39_valid_login.py
        test_tc40_invalid_login.py
        test_tc42_val_billpay_invalid_amount.py
        test_tc44_new_user_account_creation.py
        test_tc45_open_new_savings.py
        test_tc46_tx_funds_between_accounts.py
    api/.gitkeep                        Future API tests
    integration/.gitkeep                Future integration tests
utils/console.py                        Console colors and test banners
conftest.py                             Loads the fixtures plugin and sets UTF-8 output
pytest.ini                              Discovery, markers, browser defaults
requirements.txt                        Active dependency pins
LICENSE                                 CC0 1.0 Universal
```

Page objects own locators and browser actions. Tests use those objects with pytest-playwright’s `page` fixture and keep their numbered steps and expected outcomes together. Every click, fill, and selection goes through a page method such as `login.enter_username()` or `menu.go_to_bill_pay()`; tests use locators directly only in assertions.

## Setup

[requirements.txt](requirements.txt) pins:

| Package | Version | Purpose |
| --- | --- | --- |
| pytest | 9.1.1 | Test discovery, execution, and results. |
| pytest-playwright | 0.9.0 | Browser/page fixtures and execution options. |
| playwright | 1.62.0 | Browser actions and web assertions. |

From the repository root in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Choose the intended Python installation before creating the virtual environment. In PyCharm, select `.venv\Scripts\python.exe` as the interpreter and the repository root as the working directory.

## Running the Tests

Each test registers its own customer, so any file runs alone and in any order. From the repository root:

```powershell
# All ten cases, headless and without the local action delay
.\.venv\Scripts\python.exe -m pytest -s -o "addopts=-v --tb=short" -ra
```

To run one file, add its path after `-s`, for example `tests/ui/test_tc42_val_billpay_invalid_amount.py`.

Known ParaBank defects are reported as expected failures (`XFAIL`), and `-ra` lists their defect IDs in the summary. To check whether the defects still occur, add `--runxfail`; the marked cases then run as normal tests and report failures.

To inspect discovery without opening browsers:

```powershell
.\.venv\Scripts\python.exe -m pytest --collect-only -q
```

If an existing PyCharm run configuration points to an old filename, recreate it using the Run icon beside the test in its renamed file.

[pytest.ini](pytest.ini) defaults to verbose output, short tracebacks, a visible browser, and a 500 ms action delay (`--headed --slowmo 500`). The `base_url` setting selects the public ParaBank demo for UI and API requests. To use another deployment, pass its application root with a trailing slash, for example `--base-url http://localhost:8080/parabank/`.

The `ui`, `api`, `integration`, `smoke`, and `regression` markers are registered for future use. No active test has a marker yet; select tests by path.

## Continuous Integration

The [Playwright Tests workflow](.github/workflows/playwright-tests.yml) runs on pushes to `main`, pull requests targeting `main`, and manual runs from the GitHub Actions tab. Pushes and pull requests that only change Markdown files, `docs/`, or `LICENSE` do not start a run, because they cannot change test results and each run adds load to the public demo. A manual run always runs the full suite.

- Uses Ubuntu and Python 3.12.
- Installs the pinned Python dependencies, Chromium, and its system dependencies.
- Runs all ten cases in one step. Each test registers its own customer, so no case depends on another.
- Runs Chromium headlessly, removes the local action delay, and displays printed steps. The run continues after failures.
- Reports the [known ParaBank defects](docs/known-defects.md) as expected failures. Any other failure, a setup error, or an unexpected pass of a strict marker fails the run.
- Writes a JUnit XML report and keeps a Playwright trace and screenshot for each failed case. The **Upload test results** step saves them as the `test-results` artifact for 14 days, including when the run fails.
- A manual run can check **Report known ParaBank defects as failures**. This adds `--runxfail`, so the marked cases report failures and keep their evidence.

Results are in the **Run UI tests** log and the `test-results` artifact. If a customer fixture fails, pytest reports a setup error instead of a test failure, which separates registration or demo problems from application defects. Read each CI run for its own result.

Artifacts on a public repository can be downloaded by any signed-in GitHub user. A trace records the generated password that a test types into the login form; these belong to throwaway customers on the public demo.

The public demo runs behind Cloudflare and can limit how fast a run sends requests. In the [second December 8, 2026 CI run](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/47953974824), one TC-42 case received HTTP 429 (Too Many Requests) while reading its account, and the next case failed setup with the same status. The API helpers now wait and retry a request refused with HTTP 429, up to three attempts, and use the `Retry-After` header when the demo sends one. If the limit continues, the failure names it. Browser page loads are not retried.

## Console Output

Use `-s` to show the printed steps. All six test functions follow the style saved in [tests/ui/AGENTS.md](tests/ui/AGENTS.md):

- Blue `◆` title banner with the test-case ID.
- Cyan `› [number]` step labels with space between steps.
- Dim, indented `↳ Expected:` descriptions.
- Green `✓ PASS` after the checks complete.

The colors and the title and pass banners are defined once in [utils/console.py](utils/console.py). Each test prints its own steps with `print()` beside the action it describes. Output is written as UTF-8, so the symbols also work when a Windows run is redirected to a file. Expected-result text describes the intended outcome; Playwright assertions enforce the implemented checks.

## Test Data

The `credentials` fixture in [fixtures/customer.py](fixtures/customer.py) registers a new customer for each test that needs one. It submits ParaBank's registration form over HTTP in a request session separate from the browser, so each test still starts signed out. ParaBank opens one account for each new customer.

TC-46 also uses the `second_account` fixture, which opens a savings account funded from the first account through ParaBank's account service. TC-44 still registers through the UI because registration is the scenario under test.

Usernames come from `uuid` and passwords from `secrets`, so repeated runs do not collide on the shared demo. Nothing is written to disk. TC-44 prints its username and `Password: [hidden]`. TC-40 derives an incorrect combination from its own new customer.

## Reporting and Documentation

pytest supplies console results. For a TC-42 report and failure evidence:

```powershell
.\.venv\Scripts\python.exe -m pytest -s tests/ui/test_tc42_val_billpay_invalid_amount.py `
    -o "addopts=-v --tb=short" --junitxml=reports/tc42.xml `
    --tracing retain-on-failure --screenshot only-on-failure --output=test-results/tc42
```

Generated reports and Playwright artifacts are ignored by Git. The command above creates local failure evidence. CI uses the same options for every case and uploads the results; see [Continuous Integration](#continuous-integration). Testiny integration is planned.

- [Known defects](docs/known-defects.md): defect IDs, evidence, and how the `xfail` markers work.
- [Test strategy](docs/test-strategy.md): implemented approach and future scope.
- [Test cases](docs/test-cases.md): six implemented scenarios and planned coverage.
- [Validation record](docs/validation-2026-11-16.md): dated commands, results, and invalid-payment evidence.
- [Defect report example](docs/defect-report-example.md): an illustrative template with placeholder evidence names.

## Next Development Steps

- Automate additional invalid combinations and missing-field validation.
- Add logout, valid bill payments, and further account-service edge cases.
- Develop API and integration tests in their placeholder directories.

See [LICENSE](LICENSE) for the CC0 1.0 Universal terms.
