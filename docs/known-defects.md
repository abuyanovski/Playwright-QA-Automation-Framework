# Known ParaBank Defects

These are ParaBank behaviors that the tests found on the public demo and are written to reject. Each one has a defect ID and an `xfail` marker on the affected case. CI then reports the known failure as an expected failure (`XFAIL`) and fails only on new problems.

| ID | Defect | Affected case | Marker |
| --- | --- | --- | --- |
| PB-001 | Invalid login opened another customer's account | TC-40 | Not strict |
| PB-002 | Bill Pay confirms zero and negative amounts | TC-42 `zero` and `negative` | Strict |
| PB-003 | Bill Pay shows a server error instead of amount feedback for `25abc` | TC-42 `mixed` | Strict |

## How the Markers Work

- The assertions are unchanged. A marker changes how pytest reports the failure, not what the test checks.
- Each marker matches the failure message of the assertion that exposes its defect. A setup error, an HTTP 429 limit, or any other failed assertion in the same case still fails the run.
- PB-002 and PB-003 are strict. If ParaBank fixes either defect, the case passes unexpectedly and CI fails, as a reminder to remove the marker and update this page.
- PB-001 is not strict because TC-40 has passed in some runs. A pass is reported as `XPASS` and does not fail CI.
- The marker reasons start with the defect ID, so the pytest summary (`-ra`) and the JUnit report show which defect each expected failure belongs to.

To check whether the defects still occur, run the cases with the markers turned off:

```powershell
.\.venv\Scripts\python.exe -m pytest -s -o "addopts=-v --tb=short" -ra --runxfail
```

In GitHub Actions, start the workflow manually and check **Report known ParaBank defects as failures**. Failed cases keep a Playwright trace and screenshot in the run's `test-results` artifact.

## PB-001: Invalid login opened another customer's account

**Test:** [TC-40](../tests/ui/test_tc40_invalid_login.py). The test registers its own customer, then submits that customer's username and password with `_invalid` appended.

- **Expected:** Incorrect credentials are rejected, a login error appears, and account information stays hidden.
- **Actual:** In the [December 8, 2026 CI run](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/47953302896), ParaBank showed Accounts Overview, Log Out, and balances for a different customer. The welcome name and both account numbers belonged to someone else; the test's customer has a different name and one account. The page snapshot in the run log shows the other customer's details; they are not repeated here.
- **Failing check:** the rejection checks in steps 5 to 7. In that run, the login panel was missing.

The observation suggests that invalid credentials can open another customer's session on the public demo. The cause is not known from the test results alone.

| Date | Run | TC-40 result |
| --- | --- | --- |
| October 7, 2026 | [CI](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/37704360018) | Failed; the run had three tests and produced 2 passed, 1 failed. The page showed "Welcome Anton Tester", Accounts Overview, Log Out, and balances. All test customers then shared that name, so the message could not show whose account had opened. |
| November 16, 2026 | Local | Passed |
| December 8, 2026 | CI, five full-suite runs | Failed in all five |
| December 8, 2026 | Local, markers on and off | Passed in both runs |
| December 8, 2026 | CI with markers on: [pull request](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126163866) and [`main`](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126581537) | Passed in both (`XPASS`) |
| December 8, 2026 | [Manual CI, markers off](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126933952) | Passed |

## PB-002: Bill Pay confirms zero and negative amounts

**Test:** [TC-42](../tests/ui/test_tc42_val_billpay_invalid_amount.py) `zero` (`0.00`) and `negative` (`-25.00`).

- **Expected:** The amount is rejected with feedback, no confirmation appears, and the balance and transaction history stay the same.
- **Actual:** ParaBank shows a payment confirmation for both amounts.
- **Failing check:** the confirmation check in step 8, which runs before the balance and history checks. The failure message still includes the balance change and any new transaction IDs.

The effect on the account has changed between runs:

| Date | Run | Account effect |
| --- | --- | --- |
| November 16, 2026 | [Local](validation-2026-11-16.md) | Both amounts created a transaction. The negative payment raised the balance from $125.00 to $150.00. |
| December 8, 2026 | [CI](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/47958615884) | The balance stayed at $515.50 and no transaction was recorded. |
| December 8, 2026 | Local, `--runxfail` | Both amounts created a transaction. The negative payment raised the balance from $515.50 to $540.50. |
| December 8, 2026 | [Manual CI, markers off](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/48126933952) | The zero payment was confirmed and created a transaction; the balance stayed at $515.50. The negative result is unknown: ParaBank answered HTTP 429 when the test read the account after submitting the payment. |

## PB-003: Bill Pay shows a server error for `25abc`

**Test:** [TC-42](../tests/ui/test_tc42_val_billpay_invalid_amount.py) `mixed` (`25abc`).

The page checks the amount with `parseFloat`, which reads `25abc` as 25, so the amount reaches the server.

- **Expected:** "Please enter a valid amount."
- **Actual:** "An internal error has occurred and has been logged." The payment is not processed; the balance and transaction history stay the same.
- **Failing check:** the feedback text check in step 9. The marker matches only when the feedback shows this server error.

First seen in the [December 8, 2026 CI run](https://github.com/abuyanovski/Playwright-QA-Automation-Framework/actions/runs/47956114005). It occurred again in the later December 8 CI run, in the local run with markers on, in the pull request and `main` CI runs after the markers were added, and in the manual CI run with the markers off.
