# Floating Flavors — Full-Stack Food Delivery & Catering Platform

Monorepo containing the Android application, React web application, PHP REST backend, and Python AI RAG chatbot backend.

## Project Structure

```
FloatingFlavors/
├── android-frontend/   # Kotlin + Jetpack Compose + MVVM Android app
├── web-app/            # React + Vite + TypeScript + Tailwind CSS web app
├── php-backend/        # PHP + MySQL REST API (JWT auth, orders, catering, tracking)
└── ai-backend/         # Python FastAPI + ChromaDB RAG AI assistant
```

## Quick Start

### 1. PHP Backend (`php-backend/`)
- Serve via XAMPP Apache + MySQL (`floating_flavors_api` under `htdocs`).
- Configure database and JWT/Firebase credentials in `php-backend/config.php`.

### 2. AI Chatbot Backend (`ai-backend/`)
```bash
cd ai-backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 3. Web App (`web-app/`)
```bash
cd web-app
npm install
npm run dev
```

### 4. Android App (`android-frontend/`)
- Open `android-frontend/` in Android Studio, sync Gradle, and run on emulator or physical device.
