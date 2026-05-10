package com.pathwise.selenium;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

class TC01_RoadmapGenerationTest extends PathWiseTestSupport {

    @Test
    void tc01_roadmap_generation() {
        login();
        driver.get(BASE_URL + "/roadmap");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(20));
        wait.until(ExpectedConditions.elementToBeClickable(
                By.xpath("//button[contains(.,'Generate Roadmap')]"))).click();
        wait.until(ExpectedConditions.visibilityOfElementLocated(
                By.cssSelector(".simple-modal input[type='text']")));
        WebElement goal = driver.findElement(By.cssSelector(".simple-modal input[type='text']"));
        goal.clear();
        goal.sendKeys("Learn Python for data analysis");
        driver.findElement(By.cssSelector(".simple-modal .modal-actions button.btn-primary")).click();

        WebDriverWait longWait = new WebDriverWait(driver, Duration.ofSeconds(120));
        longWait.until(d -> {
            try {
                return !d.findElements(By.cssSelector(".skill-card")).isEmpty()
                        || !d.findElements(By.cssSelector(".roadmap-timeline")).isEmpty();
            } catch (Exception e) {
                return false;
            }
        });
        screenshot("TC01_roadmap_generation");
        boolean ok = !driver.findElements(By.cssSelector(".skill-card")).isEmpty()
                || !driver.findElements(By.cssSelector(".step-card")).isEmpty();
        Assertions.assertTrue(ok, "Expected roadmap skills or steps after generation");
        printTestPassed();
    }
}
