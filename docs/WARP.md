# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.
``

Repository overview
- Frontend: React + Vite app at the repo root (vite.config.js, package.json). Styling via TailwindCSS; routing via react-router-dom; charts via Recharts; animations via Framer Motion; icons via Lucide.
- Backend: Django 5 project in Backend/ with an api app and a MySQL database configuration. Django REST Framework and CORS headers are enabled.

Common commands
Frontend (Vite + React)
- Install deps: npm install
- Start dev server: npm run dev
- Build for production: npm run build
- Preview production build locally: npm run preview
- Linting/tests: no frontend linter or test runner is configured in package.json.

Backend (Django + MySQL)
- Install Python deps (derived from INSTALLED_APPS and DB backend):
  - python -m pip install django djangorestframework django-cors-headers mysqlclient
- Apply migrations: python manage.py migrate
- Run dev server: python manage.py runserver
- Run all tests: python manage.py test
- Run a single test (example): python manage.py test api.tests.ModuleName.TestClass.test_method

Key architecture and flow
Frontend
- Built as a single-page application using Vite (vite.config.js) and React 18. React Router provides client-side navigation. TailwindCSS is used for utility-first styling.
- Data visualization uses Recharts; animations use Framer Motion; icons provided by lucide-react.
- The app is intended to consume REST endpoints from the Django backend (see Backend/api). Use fetch/axios to call URLs under /api/ (e.g., /api/test/ during development).

Backend
- Django project: Backend/backend (settings.py, urls.py) with a local api app at Backend/api.
  - INSTALLED_APPS includes rest_framework and corsheaders; middleware includes CorsMiddleware with CORS_ALLOW_ALL_ORIGINS = True (development).
  - Database engine is django.db.backends.mysql with placeholder NAME/USER/PASSWORD in settings.py; update for your environment.
- URL routing: Backend/backend/urls.py includes path('api/', include('api.urls')).
  - Example endpoint: Backend/api/urls.py maps 'test/' to views.test_api, returning JSON {"message": "API is working!"}.
- Typical local dev addresses:
  - Backend: http://localhost:8000/api/test/
  - Frontend: http://localhost:5173 (Vite default)

Important notes from READMEs
- Root README.md: outlines stack (React + Vite, Tailwind, Recharts, Framer Motion, Lucide, React Router) and quick start: npm install; npm run dev. Frontend UI includes social feed, analytics dashboard, chatbot UI stub, campaign browsing, and donation forms.
- Backend/README.md: describes configuring MySQL settings in Backend/backend/settings.py and testing the API at http://localhost:8000/api/test/.

AI assistant rules and additional guides
- No CLAUDE.md, Cursor rules (.cursor/rules/ or .cursorrules), or Copilot instructions (.github/copilot-instructions.md) were found.
