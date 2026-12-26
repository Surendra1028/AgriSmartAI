# Smart Agriculture AI Platform — Frontend (React + Vite + Tailwind)

Web interface for the Smart Agriculture AI Platform, connecting to the Django REST Framework backend in `../backend`.

## Structure

```
frontend/
├── index.html          # HTML entry point
├── package.json        # Dependencies and npm scripts
├── vite.config.js      # Vite + React + Tailwind v4 configuration
├── .env.example        # API base URL template (VITE_API_URL)
├── docs/               # Frontend build check and language support docs
└── src/
    ├── main.jsx        # React root mount
    ├── index.css       # Tailwind CSS imports and base styles
    ├── api.js          # Axios client with Bearer JWT interceptor
    ├── i18n.js         # English (en), Telugu (te), and Hindi (hi) translations
    └── App.jsx         # Auth flow, navigation, prediction modules, and history view
```

## Setup & Run

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open http://localhost:5173 (make sure the Django backend is running on http://127.0.0.1:8000).

## Production Build

```bash
npm run build
npm run preview
```

Output is written to `frontend/dist/`.
