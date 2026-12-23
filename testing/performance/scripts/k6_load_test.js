import http from 'k6/http';
import { check, sleep } from 'k6';

const PHP_BASE = __ENV.PHP_API_BASE_URL || 'http://127.0.0.1/floating_flavors_api';
const AI_BASE = __ENV.AI_CHATBOT_BASE_URL || 'http://127.0.0.1:8000';

export const options = {
  stages: [
    { duration: '15s', target: 5 },
    { duration: '30s', target: 10 },
    { duration: '15s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<1000'],
    http_req_failed: ['rate<0.02'],
  },
};

export default function () {
  const menuRes = http.get(`${PHP_BASE}/get_menu.php`);
  check(menuRes, { 'get_menu 200': (r) => r.status === 200 });

  const bookingMenuRes = http.get(`${PHP_BASE}/get_menu_for_booking.php`);
  check(bookingMenuRes, { 'get_menu_for_booking 200': (r) => r.status === 200 });

  const chatRes = http.post(
    `${AI_BASE}/chat`,
    JSON.stringify({ message: 'hi', role: 'User', user_id: 1 }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(chatRes, { 'chatbot 200': (r) => r.status === 200 });

  sleep(1);
}
