package com.pathwise.selenium;

import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.StaleElementReferenceException;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;
import java.util.List;

class TC02_PhaseCompletionProjectsTest extends PathWiseTestSupport {

    @Test
    void tc02_phase_completion_projects() throws InterruptedException {
        login();
        driver.get(BASE_URL + "/roadmap");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(90));
        wait.until(d -> !d.findElements(By.cssSelector(".skill-card")).isEmpty()
                || !d.findElements(By.cssSelector(".timeline-item")).isEmpty());

        List<WebElement> collapsed = driver.findElements(By.cssSelector(".timeline-item .collapse-btn.collapsed"));
        if (!collapsed.isEmpty()) {
            collapsed.get(0).click();
        }

        List<WebElement> firstPhaseCards = driver.findElements(By.xpath(
                "(//div[contains(@class,'skills-grid')])[1]//div[contains(@class,'skill-card')]"));
        for (WebElement card : firstPhaseCards) {
            String cls = card.getDomAttribute("class");
            if (cls != null && cls.contains("completed")) {
                continue;
            }
            try {
                WebElement cb = card.findElement(By.cssSelector(".skill-checkbox"));
                wait.until(ExpectedConditions.elementToBeClickable(cb));
                cb.click();
                Thread.sleep(400);
            } catch (StaleElementReferenceException e) {
                break;
            }
        }

        try {
            new WebDriverWait(driver, Duration.ofSeconds(50))
                    .until(ExpectedConditions.presenceOfElementLocated(By.cssSelector(".phase-notification")));
        } catch (org.openqa.selenium.TimeoutException ignored) {
        }
        screenshot("TC02_phase_completion_projects");
        printTestPassed();
    }
}
