// k6 load test of Project Sentinel (DSGF checklist C-05, D-03): concurrent analysts using the console and the API.
// Run with compliance/tools/load-test.sh, which passes:
//   BASE_URL   the console address (https://<host>)
//   TOKEN      an access token of an analyst account (sign-in is rate limited, so all virtual users share one)
//   VUS        concurrent users at the plateau (default 50); DURATION the plateau's length (default 5m)
// Each virtual user repeats a typical analyst visit: the dashboard, the feeds, a page of a list, an analytics view,
// with 2-5 seconds of reading time between pages. Thresholds are the proposed SRS targets (checklist B-06).
import http from 'k6/http';
import { check, group, sleep } from 'k6';

const BASE = (__ENV.BASE_URL || 'https://sentinel.localhost').replace(/\/$/, '');
const TOKEN = __ENV.TOKEN;
const VUS = parseInt(__ENV.VUS || '50', 10);
const DURATION = __ENV.DURATION || '5m';

export const options = {
  insecureSkipTLSVerify: __ENV.INSECURE === '1',
  scenarios: {
    analysts: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '1m', target: VUS },
        { duration: DURATION, target: VUS },
        { duration: '30s', target: 0 },
      ],
      gracefulRampDown: '30s',
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    'http_req_duration{kind:api}': ['p(95)<1000'],
    'http_req_duration{kind:dashboard}': ['p(95)<2000'],
    'http_req_duration{kind:console}': ['p(95)<1500'],
    checks: ['rate>0.99'],
  },
  summaryTrendStats: ['avg', 'min', 'med', 'p(90)', 'p(95)', 'p(99)', 'max'],
};

const auth = { Authorization: `Bearer ${TOKEN}` };

function get(path, kind, name) {
  const res = http.get(`${BASE}${path}`, { headers: kind === 'console' ? {} : auth, tags: { kind, name: name || path } });
  check(res, { [`${name || path} is 200`]: (r) => r.status === 200 });
  return res;
}

export function setup() {
  if (!TOKEN) throw new Error('TOKEN is required (an analyst access token)');
  const me = http.get(`${BASE}/api/v1/users/me/`, { headers: auth });
  if (me.status !== 200) throw new Error(`the token does not work: HTTP ${me.status}`);
}

export default function () {
  group('dashboard', () => {
    get('/dashboard', 'console', 'console /dashboard');
    get('/api/v1/dashboard/overview/', 'dashboard');
    get('/api/v1/dashboard/trending/', 'dashboard');
    get('/api/v1/dashboard/sentiment-trends/', 'dashboard');
    get('/api/v1/posts/recent/', 'api');
    get('/api/v1/news/recent/', 'api');
    get('/api/v1/alerts/stats/', 'api');
  });
  sleep(2 + Math.random() * 3);
  group('lists', () => {
    const page = 1 + Math.floor(Math.random() * 20);
    get(`/api/v1/posts/?page=${page}`, 'api', '/api/v1/posts/?page=N');
    get('/api/v1/sessions/', 'api');
    get('/api/v1/signals/', 'api');
    get('/api/v1/alerts/?status=new', 'api', '/api/v1/alerts/?status=new');
  });
  sleep(2 + Math.random() * 3);
  group('analytics', () => {
    get('/api/v1/dashboard/analytics/keywords/', 'dashboard');
    get('/api/v1/dashboard/analytics/platforms/', 'dashboard');
    get('/api/v1/dashboard/analytics/engagement/', 'dashboard');
    get('/api/v1/dashboard/analytics/timeline/', 'dashboard');
  });
  sleep(2 + Math.random() * 3);
}
