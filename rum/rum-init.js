// Elastic RUM agent: page loads, route changes, JS errors and user interactions,
// linked to backend traces through distributedTracingOrigins.
import { init as initApm } from '@elastic/apm-rum';

const apm = initApm({
  serviceName: 'customer-portal-web',
  serviceVersion: window.__APP_VERSION__,
  serverUrl: 'https://apm.example.com',
  environment: 'production',
  distributedTracingOrigins: ['https://api.example.com'],  // adds traceparent to API calls
  transactionSampleRate: 0.2,                              // 20% of page loads, all errors
  breakdownMetrics: true,
});

// Tag sessions without collecting personal data.
apm.addLabels({ app_region: 'us-east', release_channel: 'stable' });

export default apm;
