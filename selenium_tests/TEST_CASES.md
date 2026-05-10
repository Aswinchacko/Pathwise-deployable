# PathWise — six automated test cases (Selenium + JUnit 5)

Target: dashboard at `http://localhost:5173` (override with `PATHWISE_BASE_URL`). Implementation: one class per case — [`TC01_RoadmapGenerationTest.java`](src/test/java/com/pathwise/selenium/TC01_RoadmapGenerationTest.java) … `TC06_ChatbotTest.java`, plus shared [`PathWiseTestSupport.java`](src/test/java/com/pathwise/selenium/PathWiseTestSupport.java). Each test ends with `System.out.println("Test passed")` to match classic Selenium console output.

| ID | Feature | Route | Main backend / notes |
|----|---------|-------|----------------------|
| TC01 | Roadmap generation | `/roadmap` | `POST http://localhost:8000/api/roadmap/generate-roadmap` |
| TC02 | Phase complete → project recommendations | `/roadmap` | Completes first phase skills; `POST http://localhost:5003/api/recommend/phase` (notification optional if service down) |
| TC03 | Mentors displayed | `/mentors` | UI calls `POST http://localhost:8001/api/mentors/scrape` ([Mentors.jsx](../dashboard/src/pages/Mentors.jsx)) |
| TC04 | Resume parsing | `/resume-parser` | `POST http://127.0.0.1:8005/parse` + fixture [`fixtures/sample_resume.txt`](fixtures/sample_resume.txt) |
| TC05 | Micro-learning | `/micro-learning` | `http://localhost:8006/api/v1/microlearning/...` |
| TC06 | Chatbot | `/chatbot` | `POST http://localhost:8004/chat` |

## Preconditions (all UI tests)

1. **Auth:** `PATHWISE_TEST_EMAIL` and `PATHWISE_TEST_PASSWORD` for a valid PathWise user ([Login.jsx](../dashboard/src/pages/Login.jsx): `#email`, `#password`, `button.submit-btn`).
2. **Services:** Start auth (`5000`), dashboard (`5173`), and the backends needed for each case (see table).
3. **Chrome** installed; WebDriverManager downloads a matching ChromeDriver on first run.

## Expected results

- **TC01:** After “Generate Roadmap”, `.skill-card` or `.step-card` appears; screenshot `screenshots/TC01_roadmap_generation.png`.
- **TC02:** First-phase skill checkboxes clicked; optional `.phase-notification`; screenshot `TC02_phase_completion_projects.png`.
- **TC03:** `.mentor-card-new` or error/hero state; screenshot `TC03_mentors_display.png`.
- **TC04:** File uploaded; parsed UI or error visible; screenshot `TC04_resume_parsing.png`.
- **TC05:** `.topic-card` or micro-learning shell; screenshot `TC05_micro_learning.png`.
- **TC06:** User message + at least one `.message.bot`; screenshot `TC06_chatbot.png`.

## Run

```powershell
cd d:\PathWise\selenium_tests
$env:PATHWISE_TEST_EMAIL="you@example.com"
$env:PATHWISE_TEST_PASSWORD="yourpassword"
mvn test
```

Screenshots are written under `selenium_tests/screenshots/`.
