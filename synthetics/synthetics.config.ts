import type { SyntheticsConfig } from '@elastic/synthetics';

export default (env: string) => {
  const config: SyntheticsConfig = {
    params: {
      baseUrl: env === 'production' ? 'https://www.example.com' : 'https://staging.example.com',
      testUser: process.env.SYNTH_TEST_USER ?? '',
      testPassword: process.env.SYNTH_TEST_PASSWORD ?? '',
    },
    playwrightOptions: { ignoreHTTPSErrors: false },
    monitor: {
      schedule: 10,
      privateLocations: ['aws-us-east-1-private'],
    },
    project: {
      id: 'customer-journeys',
      url: process.env.KIBANA_URL ?? 'http://localhost:5601',
      space: 'default',
    },
  };
  return config;
};
