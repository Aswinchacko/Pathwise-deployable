package com.pathwise.selenium;

import io.github.bonigarcia.wdm.WebDriverManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Assumptions;
import org.junit.jupiter.api.BeforeEach;
import org.openqa.selenium.By;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.io.IOException;
import java.io.InputStream;
import java.net.URISyntaxException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Properties;

/**
 * Shared setup: new ChromeDriver per test. Credentials: env vars or {@code local-test.properties}
 * in the {@code selenium_tests} module (see {@code local-test.properties.example}).
 */
abstract class PathWiseTestSupport {

    static final Path SCREENSHOT_DIR;
    static final Path FIXTURE_RESUME;
    static final String BASE_URL;
    static final String TEST_EMAIL;
    static final String TEST_PASSWORD;

    static {
        try {
            Path moduleRoot = resolveModuleRoot();
            SCREENSHOT_DIR = moduleRoot.resolve("screenshots");
            Files.createDirectories(SCREENSHOT_DIR);
            FIXTURE_RESUME = moduleRoot.resolve("fixtures").resolve("sample_resume.txt");
            BASE_URL = firstNonBlank(System.getenv("PATHWISE_BASE_URL"), "http://localhost:5173").replaceAll("/$", "");

            String email = firstNonBlank(System.getenv("PATHWISE_TEST_EMAIL"), "");
            String password = firstNonBlank(System.getenv("PATHWISE_TEST_PASSWORD"), "");
            Path local = moduleRoot.resolve("local-test.properties");
            if ((email.isBlank() || password.isBlank()) && Files.isReadable(local)) {
                Properties p = new Properties();
                try (InputStream in = Files.newInputStream(local)) {
                    p.load(in);
                }
                if (email.isBlank()) {
                    email = firstNonBlank(p.getProperty("PATHWISE_TEST_EMAIL"), firstNonBlank(p.getProperty("email"), ""));
                }
                if (password.isBlank()) {
                    password = firstNonBlank(p.getProperty("PATHWISE_TEST_PASSWORD"), firstNonBlank(p.getProperty("password"), ""));
                }
            }
            TEST_EMAIL = email;
            TEST_PASSWORD = password;
        } catch (IOException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    /**
     * Prefer directory containing {@code fixtures/}, even when {@code user.dir} is repo root (IDE default).
     */
    private static Path resolveModuleRoot() {
        try {
            Path code = Path.of(PathWiseTestSupport.class.getProtectionDomain().getCodeSource().getLocation().toURI());
            Path p = code.toAbsolutePath().normalize();
            if (p.endsWith(Path.of("target", "test-classes"))) {
                return p.getParent().getParent().getParent();
            }
            if (p.endsWith(Path.of("test-classes"))) {
                return p.getParent().getParent();
            }
        } catch (URISyntaxException | NullPointerException ignored) {
        }
        return Path.of(System.getProperty("user.dir"));
    }

    private static String firstNonBlank(String a, String b) {
        if (a != null && !a.isBlank()) {
            return a.trim();
        }
        return b == null ? "" : b;
    }

    WebDriver driver;

    @BeforeEach
    void createDriver() {
        if (TEST_EMAIL.isBlank() || TEST_PASSWORD.isBlank()) {
            System.err.println();
            System.err.println(">>> PathWise Selenium: no credentials — Chrome will NOT open. <<<");
            System.err.println("    Set PATHWISE_TEST_EMAIL + PATHWISE_TEST_PASSWORD in the environment,");
            System.err.println("    or copy local-test.properties.example -> local-test.properties in selenium_tests/");
            System.err.println("    IntelliJ: Run Configuration -> Environment variables, OR set Working directory to selenium_tests");
            System.err.println();
        }
        Assumptions.assumeFalse(TEST_EMAIL.isBlank() || TEST_PASSWORD.isBlank(),
                "Set PATHWISE_TEST_EMAIL and PATHWISE_TEST_PASSWORD (or create selenium_tests/local-test.properties)");
        WebDriverManager.chromedriver().setup();
        ChromeOptions options = new ChromeOptions();
        options.addArguments(
                "--window-size=1920,1080",
                "--disable-search-engine-choice-screen",
                "--remote-allow-origins=*");
        driver = new ChromeDriver(options);
        driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(90));
        driver.manage().timeouts().scriptTimeout(Duration.ofSeconds(120));
    }

    @AfterEach
    void quitDriver() {
        if (driver != null) {
            driver.quit();
            driver = null;
        }
    }

    void login() {
        driver.get(BASE_URL + "/login");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(45));
        wait.until(ExpectedConditions.presenceOfElementLocated(By.id("email")));
        driver.findElement(By.id("email")).clear();
        driver.findElement(By.id("email")).sendKeys(TEST_EMAIL);
        driver.findElement(By.id("password")).clear();
        driver.findElement(By.id("password")).sendKeys(TEST_PASSWORD);
        driver.findElement(By.cssSelector("button.submit-btn")).click();
        wait.until(ExpectedConditions.or(
                ExpectedConditions.urlContains("/dashboard"),
                ExpectedConditions.urlContains("/admin")));
    }

    void screenshot(String baseName) {
        try {
            byte[] png = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
            Path out = SCREENSHOT_DIR.resolve(baseName + ".png");
            Files.write(out, png);
        } catch (IOException e) {
            throw new RuntimeException("Screenshot failed: " + baseName, e);
        }
    }

    /** Same final line as typical Eclipse / Selenium sample output (stdout). */
    void printTestPassed() {
        System.out.println("Test passed");
        System.out.flush();
    }
}
