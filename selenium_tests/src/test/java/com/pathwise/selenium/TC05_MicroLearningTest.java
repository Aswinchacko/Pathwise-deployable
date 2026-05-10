package com.pathwise.selenium;

import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

class TC05_MicroLearningTest extends PathWiseTestSupport {

    @Test
    void tc05_micro_learning() throws InterruptedException {
        login();
        driver.get(BASE_URL + "/micro-learning");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(60));
        wait.until(ExpectedConditions.or(
                ExpectedConditions.presenceOfElementLocated(By.cssSelector(".topic-card")),
                ExpectedConditions.presenceOfElementLocated(By.xpath("//*[contains(text(),'Micro')]")),
                ExpectedConditions.presenceOfElementLocated(By.cssSelector(".micro-learning-page"))));
        Thread.sleep(2000);
        screenshot("TC05_micro_learning");
        printTestPassed();
    }
}
