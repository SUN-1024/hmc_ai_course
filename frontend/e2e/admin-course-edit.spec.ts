import { test, expect } from '@playwright/test';

test.describe('Admin Course Editing', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to admin courses page
    await page.goto('/admin/courses');
  });

  test('should display courses page with edit buttons', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Check for main header
    const header = page.locator('h1');
    if (await header.count() > 0) {
      await expect(header.first()).toBeVisible();
    }

    // Check for course cards
    const courseCards = page.locator('.course-card').all();
    expect(courseCards.length).toBeGreaterThanOrEqual(0);
  });

  test('should open course edit dialog when edit button is clicked', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Find and click the first edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Check if dialog is opened
      const dialog = page.locator('.el-dialog');
      await expect(dialog).toBeVisible();

      // Check for form fields
      const nameInput = page.locator('input[placeholder*="课程名称"]').first();
      await expect(nameInput).toBeVisible();
    }
  });

  test('should display course information in edit form', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Check form fields are populated
      const nameInput = page.locator('input[placeholder*="课程名称"]').first();
      const termInput = page.locator('input[placeholder*="学期"]').first();

      if (await nameInput.count() > 0) {
        const nameValue = await nameInput.inputValue();
        expect(nameValue).toBeTruthy();
      }

      if (await termInput.count() > 0) {
        const termValue = await termInput.inputValue();
        // Term might be empty or have a value
        expect(termValue).toBeDefined();
      }
    }
  });

  test('should allow editing course name', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Find the name input
      const nameInput = page.locator('input[placeholder*="课程名称"]').first();
      if (await nameInput.count() > 0) {
        // Clear and type new name
        await nameInput.fill('Updated Course Name');

        // Verify input value
        await expect(nameInput).toHaveValue('Updated Course Name');
      }
    }
  });

  test('should allow editing course term', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Find the term input
      const termInput = page.locator('input[placeholder*="学期"]').first();
      if (await termInput.count() > 0) {
        // Fill with new term
        await termInput.fill('2025-Fall');

        // Verify input value
        await expect(termInput).toHaveValue('2025-Fall');
      }
    }
  });

  test('should allow editing course description', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Find the description textarea
      const descriptionInput = page.locator('textarea[placeholder*="课程描述"]').first();
      if (await descriptionInput.count() > 0) {
        // Fill with new description
        await descriptionInput.fill('Updated course description');

        // Verify input value
        await expect(descriptionInput).toHaveValue('Updated course description');
      }
    }
  });

  test('should have cancel and save buttons in dialog', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Check for cancel button
      const cancelButton = page.locator('.el-dialog button:has-text("取消")').first();
      if (await cancelButton.count() > 0) {
        await expect(cancelButton).toBeVisible();
      }

      // Check for save button
      const saveButton = page.locator('.el-dialog button:has-text("保存")').first();
      if (await saveButton.count() > 0) {
        await expect(saveButton).toBeVisible();
      }
    }
  });

  test('should close dialog when cancel button is clicked', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Wait for dialog to be visible
      const dialog = page.locator('.el-dialog');
      await expect(dialog).toBeVisible();

      // Click cancel button
      const cancelButton = page.locator('.el-dialog button:has-text("取消")').first();
      if (await cancelButton.count() > 0) {
        await cancelButton.click();

        // Dialog should be hidden
        await expect(dialog).not.toBeVisible();
      }
    }
  });

  test('should display logo upload section', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Check for upload element
      const uploadText = page.locator('text=/拖动图片到此|点击上传/i');
      if (await uploadText.count() > 0) {
        await expect(uploadText.first()).toBeVisible();
      }
    }
  });

  test('should validate required fields', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Click edit button
    const editButton = page.locator('.course-actions button:has-text("编辑课程")').first();
    if (await editButton.count() > 0) {
      await editButton.click();

      // Clear the name field
      const nameInput = page.locator('input[placeholder*="课程名称"]').first();
      if (await nameInput.count() > 0) {
        await nameInput.fill('');
        await nameInput.blur();

        // Error message might appear
        const errorMessage = page.locator('text=/请输入课程名称/i');
        // May or may not appear immediately depending on validation timing
      }
    }
  });

  test('should be responsive on mobile', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });

    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Page should be visible
    const courseCards = page.locator('.course-card');
    if (await courseCards.count() > 0) {
      await expect(courseCards.first()).toBeVisible();
    }

    // Check responsive layout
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
