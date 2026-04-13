# ADEGuard

Production-oriented MVP for adverse drug event detection.

## Frontend
- React + Tailwind + Framer Motion
- Toast notifications (`react-hot-toast`)
- Dark mode
- Animated loading states + skeletons
- PDF upload progress
- Recharts severity visualization

## Backend
- FastAPI with stronger validation + centralized error handling
- Structured logging
- Reliable PDF text extraction with temporary file cleanup
- GPT-powered clinical explanation with deterministic fallback
- Stable report generation endpoint (`/download-report`) with optional S3 URL return

## Environment
Copy `backend/.env.example` to `backend/.env` and fill values.

## Run
### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
npm install
npm run dev
```
