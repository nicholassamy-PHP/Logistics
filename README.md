# LogiTrack Americas

All-in-one logistics management platform for the Mexico-USA-Canada corridor.

## Modules

### Fleet Management & GPS Tracking
- Vehicle registry with type classification (dry van, flatbed, reefer, hazmat, oversize, tanker, small package van, intermodal)
- Real-time GPS tracking and geofencing
- Trip management with departure/arrival times, route tracking, and border crossing monitoring
- Fuel stop logging with multi-currency support (USD, MXN, CAD)
- Rest stop and HOS (Hours of Service) compliance tracking (FMCSA/SCT)
- Driver management with license, endorsement, and visa tracking
- Maintenance scheduling and service history
- FAST card and C-TPAT certification tracking per vehicle

### Financial Management
- Revenue tracking by service category and corridor
- Expense management with trip-level cost allocation (fuel, tolls, food, lodging, customs, insurance)
- Fixed cost management (office leases, fleet insurance, software, permits)
- Invoice generation with multi-currency and MX CFDI e-invoice support
- Payroll tracking for drivers and staff
- P&L dashboard with monthly trends
- Accounts receivable monitoring (outstanding/overdue invoices)

### CRM & Sales Pipeline (Bow-Tie Model)
- Client management with industry classification and tier system
- Contact management with decision-maker tracking
- Full sales pipeline with bow-tie revenue model:
  - **Acquisition funnel** (left side): Lead → Qualified → Proposal → Negotiation → Closed Won
  - **Expansion funnel** (right side): Onboarded → Cross-Sell → Upsell → Advocate
- Opportunity tracking by service category and corridor lane
- Monthly funnel metrics (new leads, conversions, win rate)
- Quarterly forecast with committed, best-case, and total pipeline views
- Activity logging (calls, emails, meetings, notes)

### Service Categories
| Code | Service | Description |
|------|---------|-------------|
| FTL | Full Truckload | Door-to-door full truckload |
| LTL | Less Than Truckload | Consolidated shipments |
| OVERSIZE | Oversize / Overweight | Specialized permits and escorts |
| HAZMAT | Hazardous Materials | DOT/SCT compliant transport |
| REEFER | Refrigerated | Temperature-controlled |
| SMALL_PKG | Small Package | Cross-border parcel service |
| INTERMODAL | Intermodal | Rail + truck combination |
| LAST_MILE | Last-Mile | Final-mile delivery |
| REVERSE | Reverse Logistics | Returns and recalls |
| WAREHOUSE | Warehousing | Cross-border distribution |
| CUSTOMS | Customs Brokerage | Licensed brokerage services |
| CROSSDOCK | Cross-Docking | Transload at border |
| WHITE_GLOVE | White-Glove | Premium high-value handling |

### Cross-Border Operations
- Border crossing management for major MX-US and US-CA ports of entry:
  - MX-US: Laredo, El Paso, Nogales, Otay Mesa, Brownsville, Eagle Pass, Calexico
  - US-CA: Detroit, Buffalo, Blaine, Champlain, Port Huron, Sweetgrass
- Customs declaration tracking with USMCA/T-MEC compliance
- Wait time monitoring by crossing point
- FAST lane eligibility tracking

### Compliance & Regulatory
- C-TPAT (US), PIP (Canada), OEA (Mexico) trusted trader programs
- FMCSA (US) and SCT (Mexico) motor carrier compliance
- TWIC and FAST card management
- Hazmat endorsement and placard tracking
- Vehicle DOT inspection scheduling
- Driver medical certificate monitoring
- ISO and SmartWay certification tracking

### AI Assistant
- Natural language queries across all system modules
- Automated insights and alerts (maintenance, compliance, overdue invoices)
- System overview on demand
- Contextual suggestions

## Tech Stack

### Backend
- **Python / FastAPI** - REST API
- **SQLAlchemy** - ORM with SQLite (easily swappable to PostgreSQL)
- **Pydantic** - Data validation
- **JWT** - Authentication

### Frontend
- **React 18** - UI framework
- **React Router** - Client-side routing
- **CSS Variables** - Dark theme design system

## Getting Started

### Backend
```bash
cd backend
pip install -r requirements.txt
python seed_data.py          # Populate demo data
uvicorn app.main:app --reload
```

API docs available at `http://localhost:8000/docs`

### Frontend
```bash
cd frontend
npm install
npm start
```

App available at `http://localhost:3000`

## API Endpoints

| Module | Endpoints |
|--------|-----------|
| Auth | POST /api/auth/register, /login, GET /me |
| Fleet | /api/fleet/vehicles, /drivers, /trips, /fuel-stops, /rest-stops, /gps-pings, /maintenance |
| Financial | /api/financial/invoices, /expenses, /fixed-costs, /revenue, /dashboard/summary |
| CRM | /api/crm/clients, /contacts, /opportunities, /activities, /pipeline-stages, /dashboard/* |
| Services | /api/services/categories, /shipments, /customs-declarations, /border-crossings, /compliance |
| AI | /api/ai/chat, /insights |

## Target Market

Logistics companies operating across the Americas, with focus on the MX-US-CA corridor for inland transportation, specialized transport (hazmat, oversize), and small package delivery.
