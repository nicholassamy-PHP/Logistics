from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routes import auth, fleet, financial, crm, services, ai_assistant

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="All-in-one logistics management platform for the MX-US-CA corridor",
)

# CORS
cors_origins = settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=bool(settings.CORS_ORIGINS),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(fleet.router)
app.include_router(financial.router)
app.include_router(crm.router)
app.include_router(services.router)
app.include_router(ai_assistant.router)


@app.get("/")
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "modules": [
            "Fleet Management & GPS Tracking",
            "Financial Management (Revenue, Expenses, P&L)",
            "CRM & Sales Pipeline (Bow-Tie Model)",
            "Shipment Orders & Cargo Management",
            "Cross-Border Operations (MX-US-CA)",
            "Customs & Compliance (USMCA, C-TPAT, FAST)",
            "Service Categories (FTL, LTL, Hazmat, Oversize, Small Pkg, etc.)",
            "AI Assistant & Insights",
        ],
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
