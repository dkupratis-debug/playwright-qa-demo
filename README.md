# playwright-qa-demo

[![tests](https://github.com/dkupratis-debug/playwright-qa-demo/actions/workflows/tests.yml/badge.svg)](https://github.com/dkupratis-debug/playwright-qa-demo/actions/workflows/tests.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

End-to-end tests for a public practice store, written as a portfolio project by Dave Kupratis, a support/QA engineer.

The suite signs in, shops, and checks out through the page the way a customer would. Page objects keep the locators in one place, and GitHub Actions runs the same tests headless on every pull request and on every push to `main`.

![Headed Chromium run of the checkout smoke test: standard_user signs in, adds the Sauce Labs Onesie, and reaches the thank-you page](docs/checkout-smoke.gif)

The clip is [`test_checkout_completes_with_thank_you`](tests/test_checkout.py), recorded headed in Chromium. Playwright slow-motion was on for this recording so each step stays visible. The suite itself does not add delays.

## See a passing run

The verified main-branch run passed all **12 browser tests** in Chromium. It covers happy-path and error cases across sign-in, inventory, the cart, and checkout.

[![GitHub Actions summary showing a successful pytest Chromium job and an HTML report artifact](docs/chromium-ci-run.jpg)](https://github.com/dkupratis-debug/playwright-qa-demo/actions/runs/46774249004)

[Passing CI run](https://github.com/dkupratis-debug/playwright-qa-demo/actions/runs/46774249004) · [Checkout tests](https://github.com/dkupratis-debug/playwright-qa-demo/blob/2bc10331dbb5084d280331838ef5af502be4007a/tests/test_checkout.py) · [CI workflow](https://github.com/dkupratis-debug/playwright-qa-demo/blob/2bc10331dbb5084d280331838ef5af502be4007a/.github/workflows/tests.yml)

[Follow Dave on GitHub](https://github.com/dkupratis-debug) for Playwright examples that turn checkout failures into repeatable tests.

## The site under test

[Sauce Demo](https://www.saucedemo.com) (Swag Labs) is a third-party demo storefront published by [Sauce Labs](https://saucelabs.com) for trying out browser automation. This repository is not affiliated with Sauce Labs, and it does not test a site I operate.

The login page prints the demo usernames and the shared password. The tests use three of those published accounts:

| Username | Password | What the suite uses it for |
| --- | --- | --- |
| `standard_user` | `secret_sauce` | Successful login, cart, sorting, and checkout |
| `locked_out_user` | `secret_sauce` | The lockout error |
| `problem_user` | `secret_sauce` | Login works, and every product image is the demo's broken-image asset |

`performance_glitch_user` is intentionally slow, so it is not part of this suite. `error_user` and `visual_user` are printed on the login page and are also out of scope.

The tests call the live site, so a run needs outbound HTTPS to `www.saucedemo.com`. Nothing here is mocked. If Sauce Demo is down, the run fails.

## What's covered

- Successful login as `standard_user` reaches the product inventory.
- `locked_out_user` sees "Epic sadface: Sorry, this user has been locked out."
- `standard_user` with the wrong password sees the credentials error.
- Logging out from the header menu returns to the login form.
- Adding and removing items updates the cart badge, including removing the last item.
- Sorting by price (low to high) puts the onesie first and the fleece jacket last, and the prices are in ascending order.
- The cart lists the name, price, and quantity of items added from the inventory.
- Removing a line from the cart removes that item and decrements the badge.
- `problem_user` can sign in, and every catalog image points at the `sl-404` asset.
- Checkout of the onesie, with a first name, last name, and postal code, reaches the page whose heading is "Thank you for your order!"
- Checkout without a first name shows "Error: First Name is required" and stays on the information step.
- Checkout without a postal code shows "Error: Postal Code is required" and stays on the information step.

Locators prefer the `data-test` attributes the demo already publishes. The menu control is the exception: `data-test="open-menu"` is the icon, and the clickable element is the button `#react-burger-menu-btn` that sits on top of it.

Assertions use Playwright's auto-waiting `expect`. There are no `sleep` calls.

## Project layout

```
.gitignore               Python gitignore, plus reports/ and test-results/
LICENSE                  MIT license
README.md                This file
conftest.py              Base URL, browser defaults, screenshots and traces on failure
config.py                Demo usernames, password, and the default base URL
pytest.ini               Markers, Chromium, HTML report, artifact flags
ruff.toml                Lint configuration
requirements.txt         Pinned Python dependencies
docs/
  chromium-ci-run.jpg    Screenshot of the linked passing Chromium CI run
  checkout-smoke.gif     Headed Chromium recording of the checkout smoke test
pages/
  __init__.py            Page-object package
  base_page.py           data-test helper and the signed-in header
  login_page.py          LoginPage
  inventory_page.py      InventoryPage
  cart_page.py           CartPage
  checkout_page.py       CheckoutPage
  catalog.py             Product names, prices, and data-test slugs
tests/
  test_login.py
  test_inventory.py
  test_cart.py
  test_checkout.py
  test_configuration.py  Base URL precedence, without a browser
.github/workflows/tests.yml
```

`reports/` holds the HTML report. `test-results/` holds screenshots and traces from failures. Both are gitignored, along with `.pytest_cache/`. A passing run does not leave screenshots or traces behind.

## Tech stack

- Python 3.11 or newer (CI uses 3.12)
- pytest 9
- pytest-playwright and Playwright, Chromium only
- pytest-html for the report
- Ruff for lint
- GitHub Actions

Versions are pinned in `requirements.txt`.

## Run locally

Python 3.11+ has to be on `PATH` (`python` or `python3`). The first browser install downloads Chromium.

### bash

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
pytest
```

`--with-deps` installs operating-system libraries Chromium needs on Linux. On macOS, `python -m playwright install chromium` is enough.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m pytest
```

Those steps do not activate `.venv`. Bash examples below assume the virtual environment from the bash section is active. On Windows, call the interpreter in `.venv` instead:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_checkout.py
.\.venv\Scripts\python.exe -m pytest -m smoke
.\.venv\Scripts\python.exe -m pytest --headed
$env:BASE_URL = "https://www.saucedemo.com"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m playwright show-trace test-results/<test-name>/trace.zip
```

### Useful options

Open the HTML report after a run: `reports/report.html`.

Run one area:

```bash
pytest tests/test_checkout.py
pytest -m smoke
```

Watch the browser:

```bash
pytest --headed
```

Point at a different base URL. The path still has to be a Sauce Demo-compatible store, because the locators are the demo's `data-test` attributes.

```bash
BASE_URL=https://www.saucedemo.com pytest
```

```powershell
$env:BASE_URL = "https://www.saucedemo.com"
.\.venv\Scripts\python.exe -m pytest
```

Pass `--base-url` to override `BASE_URL` for a single run. When neither is set, the suite uses the default in `pytest.ini`.

When a test fails, Playwright writes a full-page screenshot and `trace.zip` under `test-results/<test-name>/`. Open a trace with:

```bash
python -m playwright show-trace test-results/<test-name>/trace.zip
```

```powershell
.\.venv\Scripts\python.exe -m playwright show-trace test-results/<test-name>/trace.zip
```

Passing tests do not keep screenshots or traces.

## How CI works

[`.github/workflows/tests.yml`](.github/workflows/tests.yml) runs on pull requests and on pushes to `main`.

1. Check out the repository and set up Python 3.12.
2. Install the pinned dependencies from `requirements.txt`.
3. Install Chromium and its operating-system libraries.
4. Run `ruff check`.
5. Run `pytest` headless against `https://www.saucedemo.com`.

The HTML report is uploaded as the `pytest-html-report` artifact on every run, including failures. Screenshots and traces are uploaded as the `playwright-traces` artifact only when the job fails. Artifacts are kept for 14 days.

The badge at the top of this file is the status of that workflow.

## License

MIT. See [LICENSE](LICENSE).
