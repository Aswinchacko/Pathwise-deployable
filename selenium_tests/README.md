# PathWise Selenium feature tests

Six **separate** test classes (`TC01_…`–`TC06_…`) for the PathWise dashboard. Maven Surefire uses `reuseForks=false` so each class runs in a **new JVM**: ChromeDriver + Selenium startup lines (often **red** / stderr in Eclipse/IntelliJ) repeat per test, then **`Test passed`** on stdout (**black**) at the end of each case. Each test saves a PNG under `screenshots/`.

## Prerequisites

- Java 17+, Maven, Google Chrome installed
- Dashboard running (default `http://localhost:5173`)
- Backend services as needed (auth `5000`, roadmap `8000`, project recommendations `5003` local / `8003` Docker, resume `8005`, micro-learning `8008`, mentors `8001` dev / `8006` Docker, chatbot `8004`, resources `8010` per [dashboard `.env`](../dashboard/.env.example))

## Credentials

Tests **do not** hard-code passwords in the repo.

### Why Chrome never opens / no “Test passed”

1. **JUnit aborts before `new ChromeDriver()`** if email or password is empty → test is **skipped**, not failed — you will **not** see Chrome and **not** see `Test passed`.
2. **Fix:** set env vars (below), **or** copy `local-test.properties.example` → `local-test.properties` in **`selenium_tests/`** and fill in email/password (`local-test.properties` is gitignored).
3. **IntelliJ:** either add **Environment variables** on the run configuration, or set **Working directory** to the **`selenium_tests`** module folder (not repo root).
4. If login or an assertion fails (auth down, roadmap API down), the test **fails** and **`Test passed` is not printed** — check the stack trace.

### Env vars

Set:

```bash
# Windows PowerShell
$env:PATHWISE_BASE_URL="http://localhost:5173"
$env:PATHWISE_TEST_EMAIL="your@email.com"
$env:PATHWISE_TEST_PASSWORD="yourpassword"
cd selenium_tests
mvn test
```

```bash
# bash
export PATHWISE_BASE_URL=http://localhost:5173
export PATHWISE_TEST_EMAIL=your@email.com
export PATHWISE_TEST_PASSWORD=yourpassword
cd selenium_tests && mvn test
```

If `PATHWISE_TEST_EMAIL` is unset, tests **abort** (Assumptions) so CI does not fail without secrets.

Or from PowerShell:

```powershell
cd selenium_tests
.\run_tests.ps1 -Email "you@example.com" -Password "yourpassword"
```

## Screenshots

After a successful run, see:

| File | Test case |
|------|-----------|
| `screenshots/TC01_roadmap_generation.png` | Roadmap generate flow |
| `screenshots/TC02_phase_completion_projects.png` | Complete first phase skills / phase notification |
| `screenshots/TC03_mentors_display.png` | Mentors page |
| `screenshots/TC04_resume_parsing.png` | Resume parser + upload |
| `screenshots/TC05_micro_learning.png` | Micro-learning page |
| `screenshots/TC06_chatbot.png` | Chatbot send + reply |

## Resume test (TC04)

Uses `fixtures/sample_resume.txt`. Plain-text uploads may call the dashboard Groq validation path; if that fails, switch the fixture to a **PDF/DOCX** named like `resume.pdf` and update the test file path, or configure Groq in the dashboard `.env`.

## Console looking like the old “red ChromeDriver + black Test passed” tutorial

1. **ChromeDriver** prints its own 4 lines to **stderr** (often **red** in Eclipse / IntelliJ). Your version will show **your** Chrome (e.g. 146), not “103” from an old screenshot — that’s normal.
2. **Selenium** `java.util.logging` lines use `src/test/resources/logging.properties`; Surefire sets `-Djava.util.logging.config.file=...` and **English** locale so timestamps look like `Mar 28, 2026 3:08:40 PM`.
3. **`Test passed`** is **`System.out`** (often **black**).
4. **IntelliJ / Eclipse:** if you run a test **without** Maven, add **VM options** on the run configuration:  
   `-Duser.language=en -Duser.country=US -Djava.util.logging.config.file=$MODULE_DIR$/src/test/resources/logging.properties`  
   (Eclipse: use `${workspace_loc:selenium_tests}/src/test/resources/logging.properties` or the absolute path.)
5. **Exact CDP line** (“Found **exact** CDP implementation”) only appears when your Chrome major matches Selenium’s CDP jar; otherwise you may see a **WARNING** about the closest version — tests can still pass.

## Full specs

See [TEST_CASES.md](./TEST_CASES.md).
