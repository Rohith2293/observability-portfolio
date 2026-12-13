// Elastic Synthetics browser journey (Playwright under the hood).
// Push with:  npx @elastic/synthetics push --auth $SYNTHETICS_API_KEY
import { journey, step, monitor, expect } from '@elastic/synthetics';

journey('Customer login and account status', ({ page, params }) => {
  monitor.use({
    id: 'customer-login',
    schedule: 5,                                   // minutes
    privateLocations: ['aws-us-east-1-private'],   // runs inside the VPC
    tags: ['tier:customer-facing', 'team:identity'],
  });

  step('Open login page', async () => {
    await page.goto(`${params.baseUrl}/login`);
    await expect(page.getByRole('heading', { name: 'Sign in' })).toBeVisible();
  });

  step('Sign in with the synthetic test account', async () => {
    await page.getByLabel('Email').fill(params.testUser);
    await page.getByLabel('Password').fill(params.testPassword);   // stored as a secret param
    await page.getByRole('button', { name: 'Sign in' }).click();
    await page.waitForURL('**/account');
  });

  step('Account status loads within budget', async () => {
    const started = Date.now();
    await expect(page.getByTestId('service-status')).toHaveText(/Active/, { timeout: 10_000 });
    const ms = Date.now() - started;
    // Fail the step (and the monitor) if the status widget is slower than the 3 s budget.
    expect(ms).toBeLessThan(3_000);
  });
});
