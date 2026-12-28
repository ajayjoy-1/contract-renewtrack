# Contract RenewTrack

Helps an appliance service company contact customers **before** their annual maintenance contracts expire (Scenario 1: Appliance service contracts).

- **Live app:** https://contract-renewtrack.vercel.app
- **Repository:** https://github.com/ajayjoy-1/contract-renewtrack
- **Login:** shared in the submission email
- The first request can take about a minute while the free server wakes up.

## The problem
The company has about 4,000 contract customers, tracked in Excel and WhatsApp groups. Staff often learn a contract has expired only when the customer calls with a breakdown, and some customers have already moved to a competitor.

## Clarifying questions and assumptions
| Question for the client | Assumption adopted |
|---|---|
| Who will use the system? | Office staff and the owner, sharing one login |
| How early should customers be contacted? | 30 days before expiry |
| Can one customer have several appliances? | Yes, each with its own contract |
| How are reminders sent? | Staff send them from their own WhatsApp |
| What is in the existing Excel file? | name, phone, appliance, start_date, expiry_date, amount |
| How long is a contract? | One year |
| When does a renewed contract start? | The day after the old one expires, or today if already lapsed |
| When can a contract be renewed? | From 30 days before expiry, or any time after it lapses |
| What should the owner see? | Expiring and lapsed counts, renewal rate, reasons for loss |
| Are payments or technician visits needed? | No |

## How the solution works
1. Staff import the existing Excel file, or add contracts one at a time.
2. The call list shows active contracts that expire within 30 days or have lapsed. Upcoming ones come first.
3. Staff open a contract, send a WhatsApp reminder and log the call with a next call date.
4. The customer stays off the list until that date.
5. The contract is renewed, or marked lost with a reason.
6. The dashboard shows what is at risk and why customers leave.

```
React (Vercel)  ->  Django REST API (Render)  ->  PostgreSQL (Render)
```

## Features
- Dashboard: contracts expiring in 7, 15 and 30 days, lapsed count, renewal rate, loss reasons
- Call list ordered by urgency
- Follow-up history and next call date, with a warning if the date is after expiry
- Click-to-chat WhatsApp reminder with a pre-filled message
- Renew or mark lost
- Search by name or phone, and filter by active, lapsed, renewed or lost
- Add a contract, or import from Excel with a report of rejected rows
- Token login

## Tech stack
| Layer | Technology |
|---|---|
| Frontend | React (JavaScript), Vite, CSS |
| Backend | Python 3.12, Django 5.2, Django REST Framework |
| Database | PostgreSQL |
| Authentication | DRF token authentication |
| Excel import | openpyxl |
| Production server | Gunicorn, WhiteNoise |
| Hosting | Vercel (frontend), Render (backend and database) |
| Version control | Git, GitHub |

## Key design decisions
- **"Lapsed" is calculated, not stored.** It comes from the expiry date, so no nightly job is needed.
- **Renewal creates a new record.** The old one is kept as history and used for the renewal rate.
- **Appliances are a separate table**, so new types can be added in admin without code changes. Names are unique ignoring case.
- **Renew and lost run in database transactions** and lock the row, to avoid double renewal.
- **Business rules live in Django**, so they apply to every request.
- **Excel import saves valid rows** and reports invalid ones by row number.

## Data model
`Customer` -> many `Contract` -> many `FollowUp`. Each contract has one `Appliance`. A renewed contract links to the previous one.

## API
All endpoints except login need the header `Authorization: Token <token>`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/login/` | Get a token |
| GET | `/api/dashboard/` | Summary numbers |
| GET | `/api/call-list/` | Contracts due for a call |
| GET | `/api/contracts/` | List, search and filter |
| GET | `/api/contracts/{id}/` | Details and history |
| POST | `/api/contracts/add/` | Add a contract |
| POST | `/api/contracts/{id}/followups/` | Log a call |
| POST | `/api/contracts/{id}/renew/` | Renew |
| POST | `/api/contracts/{id}/lost/` | Mark lost |
| GET | `/api/appliances/` | Appliance list |
| POST | `/api/import/` | Upload an Excel file |

## Project structure
```
backend/
  config/            settings and main URLs
  contracts/         models, serializers, views, importer, tests
    management/      setup_demo command
  build.sh           Render build steps
  make_sample.py     creates sample Excel data
  requirements.txt
frontend/
  src/               React screens and API helper
```

## Run locally
Requirements: Python 3.12, Node.js 22.12 or newer, PostgreSQL.

**Backend** (Windows PowerShell)
1. Create a PostgreSQL database named `renewtrack`.
2. Copy `backend/.env.example` to `backend/.env` and fill in the values.
3. Run:
```
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python make_sample.py
python manage.py setup_demo
python manage.py runserver
```
Add `DEMO_PASSWORD` to `.env` before `setup_demo` to create the `demo` user.

**Frontend** (second terminal)
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Deployment
**Database (Render):** create a PostgreSQL database and copy its Internal Database URL.

**Backend (Render web service)**
- Root directory: `backend`
- Build command: `bash build.sh` (installs packages, collects static files, migrates and loads demo data)
- Start command: `gunicorn config.wsgi:application`
- Variables: `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `PYTHON_VERSION=3.12.7`, `DEMO_PASSWORD`, `ADMIN_PASSWORD`

**Frontend (Vercel)**
- Root directory: `frontend`, framework preset: Vite
- Variable: `VITE_API_URL=https://<render-address>/api`

Set `CORS_ALLOWED_ORIGINS` on Render to the Vercel address, without a trailing slash.

## Deployment
**Database (Render):** create a PostgreSQL database and copy its Internal Database URL.

**Backend (Render web service)**
- Root directory: `backend`
- Build command: `bash build.sh` (installs packages, collects static files, migrates and loads demo data)
- Start command: `gunicorn config.wsgi:application`
- Variables: `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `PYTHON_VERSION=3.12.7`, `DEMO_PASSWORD`, `ADMIN_PASSWORD`

**Frontend (Vercel)**
- Root directory: `frontend`, framework preset: Vite
- Variable: `VITE_API_URL=https://<render-address>/api`

Set `CORS_ALLOWED_ORIGINS` on Render to the Vercel address, without a trailing slash.

## Environment variables
| Name | Used for |
|---|---|
| `SECRET_KEY`, `DEBUG` | Django settings |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Local database |
| `DATABASE_URL`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` | Production backend |
| `DEMO_PASSWORD`, `ADMIN_PASSWORD` | Demo and admin users |
| `VITE_API_URL` | Frontend API address |

## Testing
```
cd backend
python manage.py test contracts
```
Five API tests cover renewal, early renewal, closed contracts, the call list and login. Excel import and the screens were tested manually.

## Sample data
All sample data is made up. It includes upcoming and lapsed contracts, plus three invalid rows to show import validation.

## Excluded scope
| Excluded | Reason |
|---|---|
| Automatic WhatsApp or SMS | Needs a paid service and business approval |
| Payments and invoices | Not part of the renewal problem |
| Technician scheduling | A separate problem |
| User roles | One office login is enough for a prototype |
| Mobile app | The website is enough for now |

## Known limitations
- Login tokens do not expire.
- The same phone written with and without `+91` creates two customers.
- Two contracts with the same customer, appliance and start date are treated as duplicates.
- A WhatsApp reminder opens a chat, so the app cannot confirm it was sent.
- The free database expires 30 days after creation.

## Possible next steps
Automated reminders, per-staff logins, import tests and editing customer details.
