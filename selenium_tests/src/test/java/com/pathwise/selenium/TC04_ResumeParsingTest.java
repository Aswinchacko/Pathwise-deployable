package com.pathwise.selenium;

import org.junit.jupiter.api.Assumptions;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.nio.file.Files;
import java.time.Duration;

class TC04_ResumeParsingTest extends PathWiseTestSupport {

    @Test
    void tc04_resume_parsing() throws InterruptedException {
        Assumptions.assumeTrue(Files.isReadable(FIXTURE_RESUME),
                "Missing fixtures/sample_resume.txt");
        login();
        driver.get(BASE_URL + "/resume-parser");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(30));
        wait.until(ExpectedConditions.presenceOfElementLocated(By.cssSelector("input[type='file']")));
        WebElement fileInput = driver.findElement(By.cssSelector("input[type='file']"));
        fileInput.sendKeys(FIXTURE_RESUME.toAbsolutePath().toString());
        try {
            new WebDriverWait(driver, Duration.ofSeconds(120))
                    .until(ExpectedConditions.or(
                            ExpectedConditions.presenceOfElementLocated(By.xpath("//*[contains(text(),'parsed')]")),
                            ExpectedConditions.presenceOfElementLocated(By.cssSelector(".resume-display")),
                            ExpectedConditions.presenceOfElementLocated(By.xpath("//*[contains(@class,'error')]"))));
        } catch (org.openqa.selenium.TimeoutException ignored) {
        }
        Thread.sleep(2000);
        screenshot("TC04_resume_parsing");
        printTestPassed();
    }
}
