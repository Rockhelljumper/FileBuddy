// @ts-check
const { test, expect } = require('@playwright/test');

test.describe('FileBuddy Timezone Tests', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the FileBuddy application
    await page.goto('/');
    
    // Wait for the page to load
    await page.waitForSelector('[data-testid="file-table"]', { timeout: 10000 });
  });

  test('should display correct local timestamps for files', async ({ page }) => {
    // Get current time for comparison
    const now = new Date();
    
    // Look for file rows in the table
    const fileRows = await page.locator('tbody tr').all();
    expect(fileRows.length).toBeGreaterThan(0);
    
    // Check each file's timestamp
    for (let i = 0; i < Math.min(fileRows.length, 3); i++) {
      const row = fileRows[i];
      
      // Get the "ADDED" column (should be the 8th column based on the table structure)
      const timestampCell = row.locator('td').nth(7);
      const timestampText = await timestampCell.textContent();
      
      console.log(`File ${i + 1} timestamp: "${timestampText}"`);
      
      // Timestamp should not contain "in about" followed by "hours" (indicating future time)
      expect(timestampText).not.toMatch(/in about \d+ hours?/);
      
      // Should contain either "ago", "minutes", "seconds", or be a recent time
      const isValidTimestamp = 
        timestampText?.includes('ago') ||
        timestampText?.includes('minute') ||
        timestampText?.includes('second') ||
        timestampText?.includes('hour') ||
        /\w{3} \d{1,2}, \d{4} \d{1,2}:\d{2}/.test(timestampText || ''); // Format: "Aug 31, 2025 16:50"
      
      expect(isValidTimestamp).toBeTruthy();
    }
  });

  test('should show tooltip with full timestamp on hover', async ({ page }) => {
    // Get the first file row
    const firstRow = page.locator('tbody tr').first();
    const timestampCell = firstRow.locator('td').nth(7);
    
    // Hover over the timestamp cell to show tooltip
    await timestampCell.hover();
    
    // Check if tooltip appears (it should have a title attribute or show a tooltip)
    const titleAttribute = await timestampCell.getAttribute('title');
    if (titleAttribute) {
      // Title should be in format "Aug 31, 2025 16:50" or similar
      expect(titleAttribute).toMatch(/\w{3} \d{1,2}, \d{4} \d{1,2}:\d{2}/);
      console.log(`Tooltip timestamp: "${titleAttribute}"`);
    }
  });

  test('should handle multiple file types with correct timestamps', async ({ page }) => {
    // Look for different file types
    const fileRows = await page.locator('tbody tr').all();
    
    const fileTypes = ['PDF', 'TXT', 'DOCX'];
    let foundTypes = [];
    
    for (const row of fileRows) {
      const typeCell = row.locator('td').nth(5); // TYPE column
      const typeText = await typeCell.textContent();
      
      if (typeText && fileTypes.includes(typeText.toUpperCase())) {
        foundTypes.push(typeText.toUpperCase());
        
        // Check timestamp for this file type
        const timestampCell = row.locator('td').nth(7);
        const timestampText = await timestampCell.textContent();
        
        // Should not show future time
        expect(timestampText).not.toMatch(/in about \d+ hours?/);
        console.log(`${typeText} file timestamp: "${timestampText}"`);
      }
    }
    
    console.log(`Found file types: ${foundTypes.join(', ')}`);
    expect(foundTypes.length).toBeGreaterThan(0);
  });

  test('should display file count correctly', async ({ page }) => {
    // Check the stats cards at the top
    const totalFilesCard = page.locator('text=Total Files').locator('..').locator('text=/^\\d+$/');
    const totalFiles = await totalFilesCard.textContent();
    
    // Should show 7 files based on our test data
    expect(parseInt(totalFiles || '0')).toBeGreaterThanOrEqual(6);
    
    // Count actual rows in table
    const fileRows = await page.locator('tbody tr').count();
    expect(fileRows).toEqual(parseInt(totalFiles || '0'));
    
    console.log(`Total files displayed: ${totalFiles}, Rows in table: ${fileRows}`);
  });
});

test.describe('FileBuddy API Integration', () => {
  test('should receive valid timestamp format from API', async ({ page }) => {
    // Intercept API calls to check timestamp format
    let apiTimestamp = null;
    
    page.on('response', async (response) => {
      if (response.url().includes('/files/list')) {
        const data = await response.json();
        if (data && data.length > 0) {
          apiTimestamp = data[0].TimestampAdded;
          console.log(`API timestamp format: "${apiTimestamp}"`);
        }
      }
    });
    
    await page.goto('/');
    await page.waitForSelector('[data-testid="file-table"]', { timeout: 10000 });
    
    // Wait a bit for the API call to complete
    await page.waitForTimeout(2000);
    
    expect(apiTimestamp).not.toBeNull();
    
    // Should be in ISO format without timezone (will be treated as UTC)
    expect(apiTimestamp).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+$/);
  });
});
