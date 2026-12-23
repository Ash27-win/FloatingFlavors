# Project Architecture & Security/Defect Notes

## Detected Architecture
- **Mobile (`android-frontend/`)**: Kotlin + Jetpack Compose + MVVM + Retrofit + OkHttp (`TokenAuthenticator`) + Room (`NotificationDao`) + Osmdroid/Esri tiles + Firebase Messaging.
- **Web (`web-app/`)**: React 19 + Vite 8 + TypeScript + Tailwind CSS v4 + Leaflet + Esri tiles + OSRM routing.
- **PHP Backend (`php-backend/`)**: PHP 8 + MySQL PDO REST API (`middleware.php` JWT validation, role checks, multipart uploads).
- **AI Backend (`ai-backend/`)**: Python FastAPI + ChromaDB RAG chatbot on port `8000`.
- **GitHub Repository**: `https://github.com/Ash27-win/FloatingFlavors.git` (branch `master`).

## Observed Security & Configuration Notes (Documented Without Altering App Code)
1. **Unauthenticated Public Endpoints vs Protected Endpoints**: `get_menu.php`, `get_menu_for_booking.php`, `login.php`, and `register.php` are intentionally public; `run_api_security_checks.py` verifies that protected endpoints (`get_orders.php`, `get_orders_server.php`, `get_admin_analytics.php`, `delivery_dashboard.php`, `update_order_status.php`, etc.) reject missing or invalid JWTs with HTTP `401`/`403`.
2. **Debug Scripts in `php-backend/`**: Files such as `debug_login.php`, `debug_data.php`, and `test_*.php` exist in `php-backend/` for local XAMPP development. Ensure they are removed or blocked at the web server level before public hosting.
3. **Physical Device / Emulator Dependency**: Appium UI execution requires a running Appium server and attached Android emulator/device; CI runs Gradle unit tests and structural/manifest validation without an emulator.
