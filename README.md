#  URL Shortener
A full-stack URL shortener with click analytics — built with **FastAPI**, **React + Tailwind CSS**, and **PostgreSQL**.

Paste a long URL, get a short link instantly with a QR code, and track how many times each link has been clicked in a live analytics table.

---

##  Preview

**Shorten a link + get a QR code**
![Shorten a URL](screenshots/shorten-result.png)

**Track clicks on every link**
![Analytics table](screenshots/analytics-table.png)

---

##  Features

- **Instant URL shortening** using Base62-encoded short codes
- **One-click copy** of the generated short link
- **QR code generation** for every short link
- **Click analytics dashboard** — see every link's original URL and how many times it's been visited
- **Automatic redirects** with click tracking on every hit
- Clean, responsive UI built with Tailwind CSS

---

##  Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React (Vite), Tailwind CSS, lucide-react |
| Backend | FastAPI, SQLAlchemy |
| Database | PostgreSQL (hosted on [Neon](https://neon.tech)) |
| Deployment | Render (backend web service + frontend static site) |

---

##  Architecture

```
React (Vite) ──POST /shorten──▶ FastAPI ──▶ PostgreSQL (Neon)
             ◀──GET /analytics──
             
Browser ──GET /{shortCode}──▶ FastAPI ──302 redirect──▶ Original URL
                                    (click_count += 1)
```

---

##  Live Demo

- **Frontend:** [url-shortener-frontend-bj3b.onrender.com](https://url-shortener-frontend-bj3b.onrender.com)
- **Backend:** [url-shortener-backend-1042.onrender.com/docs](https://url-shortener-backend-1042.onrender.com/docs)

> ⚠️ Note: Both the frontend and backend are deployed on Render's free tier. The backend spins down after periods of inactivity, so the **first request may take 20–30 seconds** to wake it up — subsequent requests are fast.

---

## Running Locally

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # fill in your DATABASE_URL (Postgres connection string)
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000` — interactive API docs at `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
echo "VITE_API_BASE=http://localhost:8000" > .env
npm run dev
```

Frontend runs at `http://localhost:5173`

---

##  API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/shorten` | Accepts `{ "url": "..." }`, returns `{ shortCode, shortUrl }` |
| `GET` | `/{shortCode}` | Redirects to the original URL and increments click count |
| `GET` | `/analytics` | Returns a list of all shortened URLs with click counts |

---

##  Possible Improvements

- Custom aliases for short codes
- Expiring/time-limited links
- Rate limiting with Redis
- User accounts to manage personal links

---

📄 License

This project is licensed under the MIT License.

---

##  Author

**Priyanka** — [GitHub](https://github.com/priyankasrivastava-22) · [LinkedIn](https://www.linkedin.com/in/priyankasrivastava5/)