import { test, expect } from '@playwright/test';

// Helper: tiny valid 1x1 PNG buffer for upload tests
const TINY_PNG = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==',
  'base64'
);

test.describe('Atelier Local Outfit Picker E2E', () => {
  const createdItemIds = [];

  test.afterAll(async ({ request }) => {
    for (const id of createdItemIds) {
      await request.delete(`/api/items/${id}`).catch(() => {});
    }
  });

  test('loads app shell with navigation and zero console errors', async ({ page }) => {
    const errors = [];
    page.on('pageerror', (err) => errors.push(err.message));
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text());
    });

    await page.goto('/');
    await expect(page.getByRole('heading', { name: 'Atelier' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Pick Outfit' })).toBeVisible();
    await expect(page.getByRole('button', { name: /Wardrobe/i })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Steal This Look' })).toBeVisible();
    await expect(page.locator('.status-pill')).toBeVisible();
    expect(errors).toEqual([]);
  });

  test('opens settings modal and saves default city', async ({ page }) => {
    await page.goto('/');
    await page.getByRole('button', { name: 'Settings' }).click();
    await expect(page.getByRole('heading', { name: 'Settings' })).toBeVisible();

    const cityInput = page.locator('label:has-text("Default City") + input');
    const originalCity = await cityInput.inputValue();

    await cityInput.fill('Tokyo');
    await page.getByRole('button', { name: 'Save Settings' }).click();
    await expect(page.getByText('Saved!')).toBeVisible();

    // Restore original city so we leave settings clean
    await expect(page.getByRole('heading', { name: 'Settings' })).toBeHidden({ timeout: 5000 });
    await page.getByRole('button', { name: 'Settings' }).click();
    await expect(page.locator('label:has-text("Default City") + input')).toHaveValue('Tokyo');
    await page.locator('label:has-text("Default City") + input').fill(originalCity || 'London');
    await page.getByRole('button', { name: 'Save Settings' }).click();
    await expect(page.getByRole('heading', { name: 'Settings' })).toBeHidden({ timeout: 5000 });
  });

  test('wardrobe CRUD: manual add, filter, laundry toggle, and delete', async ({ page, request }) => {
    await page.goto('/');
    await page.getByRole('button', { name: /Wardrobe/i }).click();
    await expect(page.getByRole('heading', { name: 'Your Wardrobe' })).toBeVisible();

    // Add item via modal manual entry
    await page.getByRole('button', { name: 'Add Item' }).click();
    await expect(page.getByRole('heading', { name: 'Add Wardrobe Item' })).toBeVisible();
    await page.getByRole('button', { name: 'Skip to Manual Entry' }).click();

    await page.locator('label:has-text("Name") + input').fill('E2E Brown Suede Jacket');
    await page.locator('label:has-text("Category") + select').selectOption('outerwear');
    await page.locator('label:has-text("Primary Color") + input').fill('cognac brown');
    await page.locator('label:has-text("Fit") + select').selectOption('boxy');
    await page.locator('label:has-text("Fabric") + input').fill('suede');
    await page.getByRole('button', { name: 'Save to Wardrobe' }).click();

    const jacketCard = page.locator('.item-card', { hasText: 'E2E Brown Suede Jacket' });
    await expect(jacketCard).toBeVisible();

    // Track ID for cleanup
    const allItems = await (await request.get('/api/items')).json();
    const jacket = allItems.find((i) => i.name === 'E2E Brown Suede Jacket');
    if (jacket) createdItemIds.push(jacket.id);

    // Filter chips
    await page.getByRole('button', { name: 'outerwear', exact: true }).click();
    await expect(jacketCard).toBeVisible();
    await page.getByRole('button', { name: 'shoes', exact: true }).click();
    await expect(jacketCard).toBeHidden();
    await page.getByRole('button', { name: 'all', exact: true }).click();
    await expect(jacketCard).toBeVisible();

    // Laundry toggle
    await jacketCard.getByRole('button', { name: 'Mark Laundry' }).click();
    await expect(jacketCard).toHaveClass(/laundry/);
    await jacketCard.getByRole('button', { name: 'Mark Clean' }).click();
    await expect(jacketCard).not.toHaveClass(/laundry/);

    // Delete via confirm dialog
    const tempResp = await request.post('/api/items', {
      data: { name: 'E2E Temp Belt', category: 'accessory', primary_color: 'brown', color_hex: '#5a3a22' },
    });
    expect(tempResp.ok()).toBeTruthy();
    await page.reload();
    await page.getByRole('button', { name: /Wardrobe/i }).click();
    const tempCard = page.locator('.item-card', { hasText: 'E2E Temp Belt' });
    await expect(tempCard).toBeVisible();

    page.once('dialog', (dialog) => dialog.accept());
    await tempCard.getByTitle('Delete item').click();
    await expect(tempCard).toBeHidden();
  });

  test('wardrobe photo analyze & candidate model picker flow', async ({ page, request }) => {
    await page.route('**/api/items/analyze', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          image_path: '',
          analysis: {
            name: 'E2E Analyzed Cream Knit',
            category: 'top',
            subcategory: 'crewneck sweater',
            primary_color: 'cream',
            color_hex: '#f1e9d8',
            undertone: 'warm',
            fit: 'regular',
            fabric: 'merino wool',
            pattern: 'solid',
            warmth: 4,
            formality: 3,
            weather_tags: ['mild', 'cold'],
            style_tags: ['smart casual', 'old money'],
            search_query: 'cream merino crewneck sweater',
          },
          candidates: {
            provider: 'ddgs',
            query: 'cream merino crewneck sweater',
            results: [
              {
                title: 'Sample Cream Merino Sweater',
                image_url: 'https://example.com/sweater.jpg',
                thumbnail_url: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==',
                source_url: 'https://example.com/product/cream-sweater',
              },
            ],
          },
          ai_error: '',
        }),
      });
    });

    await page.goto('/');
    await page.getByRole('button', { name: /Wardrobe/i }).click();
    await page.getByRole('button', { name: 'Add Item' }).click();

    await page.locator('input[type="file"]').setInputFiles({
      name: 'knit.png',
      mimeType: 'image/png',
      buffer: TINY_PNG,
    });
    await page.getByPlaceholder(/Zara brown suede/i).fill('cream merino sweater');
    await page.getByRole('button', { name: /Analyze Photo/i }).click();

    await expect(page.getByText('Sample Cream Merino Sweater')).toBeVisible();
    await page.locator('.candidate-card').first().click();
    await expect(page.getByText(/Linked reference:/i)).toBeVisible();

    await page.getByRole('button', { name: 'Save to Wardrobe' }).click();
    const knitCard = page.locator('.item-card', { hasText: 'E2E Analyzed Cream Knit' });
    await expect(knitCard).toBeVisible();
    await expect(knitCard.locator('.cover-badge')).toHaveText('Stock');

    const allItems = await (await request.get('/api/items')).json();
    const knit = allItems.find((i) => i.name === 'E2E Analyzed Cream Knit');
    if (knit) createdItemIds.push(knit.id);
  });

  test('outfit picker generates combos, weather strip, Pinterest inspo, and saves look', async ({ page, request }) => {
    // Ensure at least two items exist
    const items = await (await request.get('/api/items')).json();
    const sampleItems = items.slice(0, 2);
    expect(sampleItems.length).toBeGreaterThanOrEqual(1);

    await page.route('**/api/outfits/pick', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          weather: {
            city: 'London, United Kingdom',
            summary: 'London, United Kingdom: 11°C to 19°C (08:00–20:00). Big temperature swing (8°C) — favor removable layers.',
            temp_min: 11,
            temp_max: 19,
            max_rain_prob: 15,
            hourly: [
              { time: '08:00', temp_c: 11, rain_prob: 10 },
              { time: '14:00', temp_c: 19, rain_prob: 5 },
              { time: '20:00', temp_c: 13, rain_prob: 15 },
            ],
          },
          outfits: [
            {
              title: 'Warm Suede Smart Casual',
              item_ids: sampleItems.map((i) => i.id),
              items: sampleItems,
              why_it_works: 'Warm cognac brown pairs effortlessly with soft cream neutrals.',
              layering_tip: 'Start with the jacket zipped in the morning; shed it at midday.',
              color_palette: ['#7B4B2A', '#F1E9D8', '#233044'],
              pinterest_query: 'brown suede jacket cream knit smart casual',
              pinterest_inspo: {
                query: 'brown suede jacket cream knit smart casual',
                deep_link: 'https://www.pinterest.com/search/pins/?q=brown+suede+jacket+cream+knit',
                results: [
                  {
                    title: 'Brown suede outfit pin',
                    thumbnail_url: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==',
                    source_url: 'https://www.pinterest.com/pin/12345/',
                  },
                ],
              },
            },
          ],
          wardrobe_gap: 'Dark brown suede loafers would elevate this combo for dinner.',
        }),
      });
    });

    await page.goto('/');
    await page.locator('.anchor-tile').nth(1).click(); // select first wardrobe item
    await page.getByRole('button', { name: 'Old Money' }).click();
    await page.getByRole('button', { name: 'Sharp', exact: true }).click();
    await page.getByRole('button', { name: 'Generate Outfits' }).click();

    await expect(page.getByText('Warm Suede Smart Casual')).toBeVisible();
    await expect(page.locator('.complete-look-cover')).toBeVisible();
    await expect(page.getByText(/Big temperature swing/i)).toBeVisible();
    await expect(page.getByText(/Open on Pinterest/i)).toBeVisible();
    await expect(page.getByText(/Dark brown suede loafers/i)).toBeVisible();

    await page.getByRole('button', { name: 'Save Look' }).click();
    await expect(page.getByRole('button', { name: 'Saved' })).toBeVisible();
  });

  test('steal this look breaks down reference photo and matches wardrobe', async ({ page, request }) => {
    const items = await (await request.get('/api/items')).json();
    const matched = items[0] || null;

    await page.route('**/api/steal-look', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          reference_image: '',
          vibe_summary: 'Relaxed earth-tone smart casual look anchored by a boxy suede jacket.',
          pieces: [
            {
              slot: 'outerwear',
              detected_item: 'Brown suede trucker jacket',
              color: 'brown',
              fit: 'boxy',
              matched_item_id: matched?.id ?? null,
              matched_item: matched,
              match_reason: 'Closest outerwear silhouette and warm undertone in your closet.',
            },
            {
              slot: 'shoes',
              detected_item: 'Espresso suede loafers',
              color: 'dark brown',
              fit: 'slim',
              matched_item_id: null,
              matched_item: null,
              match_reason: 'No loafers registered yet.',
            },
          ],
          missing_items: ['Espresso suede loafers'],
          pinterest_inspo: {
            deep_link: 'https://www.pinterest.com/search/pins/?q=brown+suede+jacket+loafers',
            results: [],
          },
        }),
      });
    });

    await page.goto('/');
    await page.getByRole('button', { name: 'Steal This Look' }).click();
    await page.locator('input[type="file"]').setInputFiles({
      name: 'inspo.png',
      mimeType: 'image/png',
      buffer: TINY_PNG,
    });
    await page.getByRole('button', { name: 'Match This Outfit' }).click();

    await expect(page.getByRole('heading', { name: 'Look Breakdown' })).toBeVisible();
    await expect(page.getByText(/Relaxed earth-tone smart casual/i)).toBeVisible();
    await expect(page.getByText(/Pieces to consider adding:/i)).toBeVisible();
    await expect(page.getByText(/Open on Pinterest/i)).toBeVisible();
  });

  test('live backend smoke checks (health, weather, pinterest search)', async ({ request }) => {
    const health = await request.get('/api/health');
    expect(health.ok()).toBeTruthy();
    const hJson = await health.json();
    expect(hJson.status).toBe('ok');

    const weather = await request.get('/api/weather?city=London&start_hour=8&end_hour=20');
    expect(weather.ok()).toBeTruthy();
    const wJson = await weather.json();
    expect(wJson.city).toContain('London');
    expect(wJson.hourly.length).toBeGreaterThan(0);

    const pin = await request.get('/api/search/pinterest?query=brown+jacket+outfit&max_results=3');
    expect(pin.ok()).toBeTruthy();
    const pJson = await pin.json();
    expect(pJson.deep_link).toContain('pinterest.com');

    const refs = await request.get('/api/references');
    expect(refs.ok()).toBeTruthy();
    const rJson = await refs.json();
    expect(rJson.styles['Daniel Simmons']).toBeTruthy();
    expect(rJson.wada_palettes.length).toBeGreaterThanOrEqual(5);
  });
});
