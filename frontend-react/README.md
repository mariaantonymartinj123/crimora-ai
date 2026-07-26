# Crimora AI — Live Frontend Redesign

This ZIP contains the redesigned React + TypeScript frontend for Crimora AI.
It preserves the existing backend API functions and adds a production-style responsive interface.

## Main improvements

- New secure login screen
- Collapsible responsive sidebar
- Live backend connection indicator
- Live date and time in the top bar
- Dark and light modes
- Modern command-center dashboard styling
- Redesigned investigation, assistant, analytics, network, forecast, reports, alerts and settings pages
- Mobile navigation and responsive layouts
- Existing FastAPI integration preserved

## Run on Windows PowerShell

```powershell
cd "YOUR_PATH\frontend-react"
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Login

```text
Username: admin
Password: Crimora@2026
```

## Backend

Start the backend separately on:

```text
http://127.0.0.1:8000
```

The Vite development proxy already forwards `/api` and `/health` requests to port 8000.

For deployment, copy `.env.example` to `.env` and set:

```env
VITE_API_BASE_URL=https://your-backend-domain.com
```

## Important

Do not copy the old `node_modules` folder. Run `npm install` after extracting this ZIP.
