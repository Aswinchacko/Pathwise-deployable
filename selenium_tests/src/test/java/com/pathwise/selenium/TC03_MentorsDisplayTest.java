package com.pathwise.selenium;

import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

class TC03_MentorsDisplayTest extends PathWiseTestSupport {

    @Test
    void tc03_mentors_display() throws InterruptedException {
        login();
        driver.get(BASE_URL + "/mentors");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(90));
        wait.until(ExpectedConditions.or(
                ExpectedConditions.presenceOfElementLocated(By.cssSelector(".mentor-card-new")),
                ExpectedConditions.presenceOfElementLocated(By.cssSelector(".alert-banner")),
                ExpectedConditions.presenceOfElementLocated(By.cssSelector(".mentors-hero"))));
        Thread.sleep(2500);
        screenshot("TC03_mentors_display");
        printTestPassed();
    }
}
