# Floating Flavors — Software Testing, Security & Performance Framework

Isolated, production-style QA automation, security, performance, and Excel test management suite for the **Floating Flavors** monorepo (`android-frontend/`, `web-app/`, `php-backend/`, `ai-backend/`).

## Directory Structure

```text
testing/
├── mobile/
│   ├── config/appium_config.py        # Appium UiAutomator2 capabilities
│   ├── pages/base_page.py             # Mobile Page Object helper
│   ├── tests/test_mobile_smoke.py     # Structural + Appium Android tests
│   └── reports/
├── website/
│   ├── config/playwright_config.py    # Playwright URLs, viewports, credentials
│   ├── pages/base_page.py             # Web Page Object helper
│   ├── tests/                         # Playwright E2E + API + role portal tests
│   └── reports/
├── security/
│   ├── configurations/                # Bandit & OWASP ZAP baseline configs
│   ├── scanners/                      # Static SAST/secrets + safe API security checks
│   └── reports/
├── performance/
│   ├── scenarios/load_profiles.json   # Controlled VU profiles (smoke/baseline/ramp/spike)
│   ├── scripts/                       # k6 & Python concurrent load runners
│   └── reports/
├── test-data/                         # Sample payloads & env.example
├── test-cases/
│   ├── generate_suite.py
│   └── Complete_Software_Testing_Suite.xlsx  # 1,200 unique cases + Summary Dashboard
└── documentation/
    └── ARCHITECTURE_AND_DEFECTS.md
```

## Prerequisites & Setup

1. **Python 3.11+**:
   ```bash
   cd testing
   pip install -r requirements.txt
   python -m playwright install chromium
   ```
2. **Environment Variables** (copy `testing/test-data/env.example` or export in shell / GitHub Secrets):
   - `WEB_BASE_URL` (default `http://localhost:5173`)
   - `PHP_API_BASE_URL` (default `http://127.0.0.1/floating_flavors_api`)
   - `AI_CHATBOT_BASE_URL` (default `http://127.0.0.1:8000`)
   - `TEST_USER_EMAIL`, `TEST_USER_PASSWORD`, `TEST_ADMIN_EMAIL`, `TEST_ADMIN_PASSWORD`, `TEST_DELIVERY_EMAIL`, `TEST_DELIVERY_PASSWORD`

## Running Each Suite

### 1. Mobile Tests
```bash
cd testing
pytest mobile/tests --junitxml=mobile/reports/junit.xml
```
- Structural/Manifest checks run everywhere.
- Live Appium UI tests (`@pytest.mark.mobile`) require an Android emulator/device and Appium server (`APPIUM_SERVER_URL=http://127.0.0.1:4723`); otherwise they skip cleanly.
- Native Gradle unit tests in `android-frontend/`:
  ```bash
  cd android-frontend
  ./gradlew testDebugUnitTest
  ```

### 2. Website Tests (Playwright + pytest)
Start the web app (`npm run dev` in `web-app/`), PHP backend (XAMPP Apache + MySQL), and AI chatbot (`uvicorn app.main:app --port 8000`), then run:
```bash
cd testing
pytest website/tests --junitxml=website/reports/junit.xml
```
Reports: `testing/website/reports/latest_summary.json`, `junit.xml`, and failure screenshots in `testing/website/reports/screenshots/`.

### 3. Security Tests (Static + Safe API Checks)
```bash
cd testing
python security/scanners/run_static_security.py
python security/scanners/run_api_security_checks.py
```
Reports: `testing/security/reports/bandit_report.json`, `static_security_summary.json`, `api_security_summary.json`.

### 4. Performance Tests (Controlled Load)
```bash
cd testing
python performance/scripts/python_load_runner.py --profile smoke
```
Or with `k6`:
```bash
k6 run testing/performance/scripts/k6_load_test.js
```
Reports: `testing/performance/reports/performance_summary.json` and `performance_raw.csv`.

## GitHub Actions Workflows
- `.github/workflows/mobile-tests.yml` — Android Gradle unit tests + `testing/mobile/tests`
- `.github/workflows/website-tests.yml` — Web lint/build + Playwright E2E against built preview server
- `.github/workflows/security-tests.yml` — Static Bandit/secret scan + `npm audit` + optional OWASP ZAP on `workflow_dispatch`
- `.github/workflows/performance-tests.yml` — Controlled `workflow_dispatch` load test (`smoke` / `baseline` / `ramp`)
