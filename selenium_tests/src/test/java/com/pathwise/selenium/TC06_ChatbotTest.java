package com.pathwise.selenium;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

class TC06_ChatbotTest extends PathWiseTestSupport {

    @Test
    void tc06_chatbot() throws InterruptedException {
        login();
        driver.get(BASE_URL + "/chatbot");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(30));
        WebElement input = wait.until(ExpectedConditions.elementToBeClickable(By.cssSelector(".chat-input-field")));
        input.sendKeys("What is PathWise in one sentence?");
        driver.findElement(By.cssSelector("button.send-button")).click();
        try {
            new WebDriverWait(driver, Duration.ofSeconds(120))
                    .until(d -> d.findElements(By.cssSelector(".message.bot")).size() >= 1);
        } catch (org.openqa.selenium.TimeoutException e) {
        }
        Thread.sleep(1500);
        screenshot("TC06_chatbot");
        Assertions.assertFalse(driver.findElements(By.cssSelector(".message.bot")).isEmpty(),
                "Expected bot reply (chatbot_service :8004)");
        printTestPassed();
    }
}
