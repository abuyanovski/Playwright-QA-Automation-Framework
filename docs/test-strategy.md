# Test Strategy

## Objective

Validate ParaBank registration, login, invalid bill payments, savings-account creation, and transfers with clear Python, Playwright, and pytest tests.

## Current Scope

- TC-44 registers a unique customer through the UI and checks confirmation and authenticated navigation.
- TC-39 logs in as a newly registered customer and checks authenticated navigation, the absence of a login error, and the Accounts Overview URL and table.
- TC-40 submits incorrect variants of a new customer's credentials and checks for rejected login, a visible error, and hidden account information.
- TC-42 checks five invalid payment amounts, validation feedback, unchanged balance and transaction history, and the ability to edit the amount after rejection.
- TC-45 opens a savings account and checks confirmation, the new account number, and the account type.
- TC-46 transfers $25, checks both balance changes using Decimal, and verifies one new source-account debit.

Each login test currently uses one credential combination.

The six test functions use Playwright page objects and pytest-playwright’s `page` fixture. TC-42 runs five amount variations, bringing discovery to ten cases. The tests own the expected outcomes and print each numbered step beside its action or assertion.

## Page Objects and Configuration

- `pages/` contains the login, registration, overview, account details, open account, transfer, and Bill Pay objects. Each owns its controls and actions, and tests call its methods for every click, fill, and selection. The account services menu holds the links shared across screens.
- `pytest.ini` sets the ParaBank base URL. Pass `--base-url` with a trailing slash to target another deployment. Page URL assertions check the configured site and path and accept ParaBank’s optional session suffix.
- `data/customer.py` holds synthetic customer details and generates credentials. `fixtures/customer.py` uses `api/customers.py` and `api/accounts.py` to register a customer for each test and, for TC-46, open a second account. Account and transaction IDs come from the running application. TC-46 uses the account number to find each balance after a transfer.
- TC-42 uses `api/accounts.py` to read the source balance and transaction IDs through the authenticated browser session while the payment form stays open.


## Planned Scope

- Additional invalid and missing-credential cases.
- Logout, valid bill payments, and additional account-service edge cases.
- Standalone API service checks and cross-layer integration tests.
- Smoke/regression classification and reporting integrations.

## Test Data

Each test that needs an account requests the `credentials` fixture, which registers a new customer with a unique username and a random password. Registration runs over HTTP in a request session separate from the browser, so the browser starts signed out. TC-46 also requests `second_account`, which opens a savings account funded from the customer's first account. TC-44 registers through the UI because registration is the scenario under test. TC-40 derives its incorrect combination in memory.

Nothing is saved between tests, so any test runs alone from a clean checkout and in any order. Passwords are hidden in the printed output.

## Execution

Use the project's virtual environment and the [README commands](../README.md#running-the-tests). A plain `pytest` run covers all ten cases, and any file runs on its own. Because each case has its own customer, an invalid payment that ParaBank processes in TC-42 cannot change another test's starting balance.

CI runs all cases in one step without fail-fast behavior, so each case reports its own result. A fixture failure appears as a setup error, which separates registration or demo problems from application defects.

Confirmed ParaBank defects are listed in [known defects](known-defects.md) and marked as expected failures (`xfail`). Each marker matches the failure message of one assertion, so a setup error or any other failure in the same case still fails the run. Strict markers also fail the run if the defect stops occurring. Add `--runxfail` to report the marked cases as normal failures.

The public demo can answer HTTP 429 (Too Many Requests) when a run sends requests too quickly. `api/rate_limit.py` waits and retries those API requests up to three times, then fails with a message that names the limit, so a rate-limited run is not reported as an application defect. Browser page loads are not retried.

Use `--collect-only` to verify discovery without browser actions and `-s` to display the numbered, colored steps. The output convention is recorded in [tests/ui/AGENTS.md](../tests/ui/AGENTS.md).

Markers are registered in `pytest.ini` but are not applied to the active tests. Select tests by file path.

## Reporting

On December 8, 2026, CI on `main` ran all ten cases on the public demo: six passed and four failed on ParaBank behavior the tests are written to reject. Those four cases are now marked as expected failures with defect IDs. See the [verification results](../README.md#verification-results) for each run and the earlier November results.

pytest provides console results and JUnit XML. CI writes a JUnit XML report, keeps a Playwright trace and screenshot for each failed case, and uploads both as the `test-results` workflow artifact. Testiny integration remains planned.

Record the affected scenario, reproduction steps, expected and actual results, and supporting evidence when investigating a failure. Keep assertions strict when the application violates the expected behavior. When a failure is a confirmed application defect, give it an ID in [known defects](known-defects.md) and mark only its failing assertion as an expected failure; do not loosen the assertion. Report application defects separately from test-code errors and setup failures, and do not count discovery as a passing execution. The [README](../README.md) records dated results.
