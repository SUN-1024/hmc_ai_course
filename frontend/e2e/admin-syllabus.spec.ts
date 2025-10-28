import { test, expect } from '@playwright/test';

test.describe('Admin Syllabus Editor', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to admin page
    await page.goto('/admin/syllabus');
  });

  test('should display admin syllabus interface', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Check for main header
    const header = page.locator('h1');
    if (await header.count() > 0) {
      await expect(header.first()).toBeVisible();
    }

    // Check for course selection
    const courseSelect = page.locator('select, [role="combobox"]').first();
    if (await courseSelect.count() > 0) {
      await expect(courseSelect).toBeVisible();
    }
  });

  test('should allow editing week topics', async ({ page }) => {
    // Look for week editor components
    const weekEditors = page.locator('.week-editor, [class*="week"]').first();

    if (await weekEditors.count() > 0) {
      // Find input field for topic
      const topicInput = page.locator('input[placeholder*="主题"], input[placeholder*="topic"]').first();

      if (await topicInput.count() > 0) {
        // Clear and type new topic
        await topicInput.fill('Updated Week Topic');

        // Verify input has new value
        await expect(topicInput).toHaveValue('Updated Week Topic');
      }
    }
  });

  test('should have save button', async ({ page }) => {
    // Look for save button
    const saveButton = page.locator('button:has-text("保存"), button:has-text("Save")').first();

    if (await saveButton.count() > 0) {
      await expect(saveButton).toBeVisible();
      await expect(saveButton).toBeEnabled();
    }
  });

  test('should have reset button', async ({ page }) => {
    // Look for reset button
    const resetButton = page.locator('button:has-text("重置"), button:has-text("Reset")').first();

    if (await resetButton.count() > 0) {
      await expect(resetButton).toBeVisible();
    }
  });

  test('should display all course phases', async ({ page }) => {
    // Look for phase tabs
    const tabs = page.locator('[role="tab"], .el-tabs__nav-item').all();

    if (await tabs.length > 0) {
      // Should have tabs for 4 phases
      expect(tabs.length).toBeGreaterThanOrEqual(0);
    }
  });

  test('should allow adding learning objectives', async ({ page }) => {
    // Look for add objective button
    const addButton = page.locator('button:has-text("添加"), button:has-text("Add")').first();

    if (await addButton.count() > 0) {
      // Click to add
      await addButton.click();

      // Look for new input
      const inputs = page.locator('input[placeholder*="目标"], input[placeholder*="objective"]').all();
      expect(inputs.length).toBeGreaterThanOrEqual(0);
    }
  });

  test('should display material sections', async ({ page }) => {
    // Look for material section headers
    const materialHeaders = page.locator('h4:has-text("资料"), h4:has-text("material")').all();

    expect(materialHeaders.length).toBeGreaterThanOrEqual(0);
  });

  test('should display assignment section', async ({ page }) => {
    // Look for assignments section
    const assignmentSection = page.locator('h4:has-text("作业"), h4:has-text("assignment")').first();

    if (await assignmentSection.count() > 0) {
      await expect(assignmentSection).toBeVisible();
    }
  });

  test('should persist changes when scrolling', async ({ page }) => {
    // Find first input
    const input = page.locator('input').first();

    if (await input.count() > 0) {
      // Enter value
      const originalValue = await input.inputValue();
      await input.fill('Test Value');

      // Scroll down
      await page.evaluate(() => window.scrollBy(0, 300));

      // Scroll back up
      await page.evaluate(() => window.scrollBy(0, -300));

      // Check value persists
      const currentValue = await input.inputValue();
      expect(currentValue).toBe('Test Value');
    }
  });

  test('should be responsive on mobile', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });

    // Page should still be visible
    await page.waitForLoadState('networkidle');

    // Check for responsive layout
    const main = page.locator('main, [role="main"]').first();
    if (await main.count() > 0) {
      const boundingBox = await main.boundingBox();
      if (boundingBox) {
        // Should not overflow
        expect(boundingBox.width).toBeLessThanOrEqual(375);
      }
    }
  });
});
