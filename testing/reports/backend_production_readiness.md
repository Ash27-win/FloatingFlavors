# Floating Flavors — Backend Production Readiness & DB Integrity Report

## 1. MySQL Database Integrity Summary
- **Database**: `floating_flavors_db` (26 tables inspected; tests executed against isolated clone `floating_flavors_test`).
- **Prepared Statements & SQL Injection**: All tested endpoints (`login.php`, `get_menu_smart_filter.php`, `place_order.php`, `update_order_status.php`, `add_menu_item.php`, `get_orders.php`) use PDO prepared statements with bound parameters.
- **Transactions & Concurrency**:
  - `place_order.php` and `verify_payment.php` wrap multi-table writes in `beginTransaction()` / `commit()` / `rollBack()`.
  - `delivery_accept_order.php` uses an atomic conditional `UPDATE ... WHERE (delivery_partner_id IS NULL OR delivery_partner_id = 0) AND status = 'CONFIRMED'` — verified under concurrent 2-thread race test (exactly 1 delivery partner wins).
  - Fixed `update_order_status.php` stock restoration crash (`Unknown column 'menu_item_id'` in `order_items`) so `CANCELLED`/`REJECTED` orders cleanly restore `menu_items.stock`.

## 2. Production Deployment Checklist
1. **Environment Variables (PHP)**: Set `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `JWT_SECRET`, `GRAPHHOPPER_API_KEY`, and `FIREBASE_SERVICE_ACCOUNT_PATH` in the production web server environment instead of relying on local defaults in `php-backend/config.php`.
2. **Environment Variables (Python AI)**: Set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, and `FRONTEND_BASE_URL` before launching `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
3. **Exclude Development/Debug Scripts**: Block or remove the 38 `debug_*.php`, `test_*.php`, `audit_*.php`, and schema-migration scripts in `php-backend/` from public web access (via `.htaccess` / Nginx `location` deny rules) before deploying.
4. **HTTPS & CORS**: Terminate TLS (HTTPS) at the reverse proxy/load balancer and restrict `Access-Control-Allow-Origin` in `php-backend/config.php` and `ai-backend/app/main.py` to production web origins.
5. **Composer & Python Dependencies**: `php-backend/vendor/` is installed via `composer install`; `ai-backend/requirements.txt` verified with FastAPI, SentenceTransformers, and FAISS/ChromaDB.
6. **Android Release URL**: Before publishing the Android app to Google Play, update `NetworkClient.BASE_URL` and `CHATBOT_BASE_URL` from the local LAN IP (`10.19.105.250`) to your production HTTPS domain (left untouched per strict frontend protection).
