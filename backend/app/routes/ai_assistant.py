import json
import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.fleet import Vehicle, Driver, Trip
from app.models.financial import Invoice, Expense, FixedCost, RevenueEntry
from app.models.crm import Client, Opportunity, PipelineStage
from app.models.services import ShipmentOrder, ServiceCategory, BorderCrossing

router = APIRouter(prefix="/api/ai", tags=["AI Assistant"])


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    data: dict | None = None
    suggestions: list[str] = []


def get_system_context(db: Session) -> dict:
    """Gather current system state for AI context."""
    now = datetime.datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    return {
        "fleet": {
            "total_vehicles": db.query(Vehicle).filter(Vehicle.is_active == True).count(),
            "in_transit": db.query(Vehicle).filter(Vehicle.status == "in_transit").count(),
            "available": db.query(Vehicle).filter(Vehicle.status == "available").count(),
            "total_drivers": db.query(Driver).filter(Driver.is_active == True).count(),
            "active_trips": db.query(Trip).filter(Trip.status.in_(["in_transit", "dispatched"])).count(),
        },
        "financial": {
            "monthly_revenue": float(
                db.query(func.coalesce(func.sum(RevenueEntry.amount), 0))
                .filter(RevenueEntry.date >= month_start)
                .scalar()
            ),
            "monthly_expenses": float(
                db.query(func.coalesce(func.sum(Expense.amount_usd), 0))
                .filter(Expense.date >= month_start)
                .scalar()
            ),
            "outstanding_invoices": float(
                db.query(func.coalesce(func.sum(Invoice.total), 0))
                .filter(Invoice.status.in_(["sent", "overdue"]))
                .scalar()
            ),
        },
        "crm": {
            "total_clients": db.query(Client).filter(Client.is_active == True).count(),
            "active_prospects": db.query(Client).filter(Client.client_type == "prospect").count(),
            "open_opportunities": db.query(Opportunity).filter(Opportunity.lost_date.is_(None), Opportunity.won_date.is_(None)).count(),
            "pipeline_value": float(
                db.query(func.coalesce(func.sum(Opportunity.value), 0))
                .filter(Opportunity.lost_date.is_(None), Opportunity.won_date.is_(None))
                .scalar()
            ),
        },
        "shipments": {
            "pending": db.query(ShipmentOrder).filter(ShipmentOrder.status == "pending").count(),
            "in_transit": db.query(ShipmentOrder).filter(ShipmentOrder.status == "in_transit").count(),
            "at_customs": db.query(ShipmentOrder).filter(ShipmentOrder.status == "at_customs").count(),
        },
    }


def process_intent(message: str, context: dict, db: Session) -> ChatResponse:
    """Process user intent and return appropriate response with data."""
    msg = message.lower().strip()

    # Fleet queries
    if any(kw in msg for kw in ["fleet", "truck", "vehicle", "trailer"]):
        if any(kw in msg for kw in ["status", "overview", "summary", "how many"]):
            return ChatResponse(
                response=(
                    f"Fleet Overview:\n"
                    f"- Total vehicles: {context['fleet']['total_vehicles']}\n"
                    f"- In transit: {context['fleet']['in_transit']}\n"
                    f"- Available: {context['fleet']['available']}\n"
                    f"- Active trips: {context['fleet']['active_trips']}\n"
                    f"- Total drivers: {context['fleet']['total_drivers']}"
                ),
                data=context["fleet"],
                suggestions=["Show vehicles in transit", "Show available trucks", "List active trips"],
            )
        if "available" in msg:
            vehicles = db.query(Vehicle).filter(Vehicle.status == "available").all()
            return ChatResponse(
                response=f"There are {len(vehicles)} vehicles available.",
                data={"vehicles": [{"id": v.id, "unit": v.unit_number, "type": v.vehicle_type} for v in vehicles]},
                suggestions=["Assign a vehicle to a trip", "Show vehicle details"],
            )

    # Financial queries
    if any(kw in msg for kw in ["revenue", "expense", "cost", "profit", "financial", "money", "invoice"]):
        fin = context["financial"]
        profit = fin["monthly_revenue"] - fin["monthly_expenses"]
        return ChatResponse(
            response=(
                f"Financial Summary (This Month):\n"
                f"- Revenue: ${fin['monthly_revenue']:,.2f}\n"
                f"- Expenses: ${fin['monthly_expenses']:,.2f}\n"
                f"- Net: ${profit:,.2f}\n"
                f"- Outstanding invoices: ${fin['outstanding_invoices']:,.2f}"
            ),
            data=fin,
            suggestions=["Show expenses by category", "List overdue invoices", "Monthly trend"],
        )

    # CRM queries
    if any(kw in msg for kw in ["client", "customer", "pipeline", "opportunity", "deal", "prospect", "funnel", "crm"]):
        crm = context["crm"]
        return ChatResponse(
            response=(
                f"CRM Overview:\n"
                f"- Total clients: {crm['total_clients']}\n"
                f"- Active prospects: {crm['active_prospects']}\n"
                f"- Open opportunities: {crm['open_opportunities']}\n"
                f"- Pipeline value: ${crm['pipeline_value']:,.2f}"
            ),
            data=crm,
            suggestions=["Show pipeline by stage", "List prospects", "Quarterly forecast"],
        )

    # Shipment queries
    if any(kw in msg for kw in ["shipment", "order", "delivery", "cargo", "freight"]):
        ship = context["shipments"]
        return ChatResponse(
            response=(
                f"Shipment Status:\n"
                f"- Pending: {ship['pending']}\n"
                f"- In transit: {ship['in_transit']}\n"
                f"- At customs: {ship['at_customs']}"
            ),
            data=ship,
            suggestions=["Show pending shipments", "Track a shipment", "Create new shipment"],
        )

    # Border / compliance
    if any(kw in msg for kw in ["border", "customs", "crossing", "compliance", "permit"]):
        crossings = (
            db.query(BorderCrossing)
            .filter(BorderCrossing.status.in_(["pending", "in_queue", "crossing"]))
            .all()
        )
        return ChatResponse(
            response=f"There are {len(crossings)} active border crossings in progress.",
            data={"active_crossings": len(crossings)},
            suggestions=["Show border wait times", "Check compliance expiry", "List crossing points"],
        )

    # Dashboard / overview
    if any(kw in msg for kw in ["dashboard", "overview", "status", "summary", "hello", "help"]):
        return ChatResponse(
            response=(
                f"Welcome to LogiTrack Americas! Here's your system overview:\n\n"
                f"Fleet: {context['fleet']['total_vehicles']} vehicles, {context['fleet']['active_trips']} active trips\n"
                f"Financial: ${context['financial']['monthly_revenue']:,.2f} revenue this month\n"
                f"CRM: {context['crm']['open_opportunities']} open opportunities worth ${context['crm']['pipeline_value']:,.2f}\n"
                f"Shipments: {context['shipments']['in_transit']} in transit, {context['shipments']['at_customs']} at customs"
            ),
            data=context,
            suggestions=[
                "Show fleet status",
                "Financial summary",
                "Pipeline overview",
                "Active shipments",
            ],
        )

    # Default
    return ChatResponse(
        response=(
            "I can help you with:\n"
            "- **Fleet**: Vehicle status, trips, drivers, fuel, maintenance\n"
            "- **Financial**: Revenue, expenses, invoices, P&L\n"
            "- **CRM**: Clients, pipeline, opportunities, forecasts\n"
            "- **Shipments**: Orders, tracking, customs, border crossings\n"
            "- **Compliance**: Certifications, permits, USMCA\n\n"
            "Try asking me something like 'Show me the fleet status' or 'How is our pipeline looking?'"
        ),
        suggestions=[
            "Fleet overview",
            "Financial summary",
            "Pipeline status",
            "Active shipments",
        ],
    )


@router.post("/chat", response_model=ChatResponse)
def ai_chat(msg: ChatMessage, db: Session = Depends(get_db)):
    context = get_system_context(db)
    return process_intent(msg.message, context, db)


@router.get("/insights")
def ai_insights(db: Session = Depends(get_db)):
    """Generate automated insights and alerts."""
    insights = []
    now = datetime.datetime.utcnow()

    # Check for vehicles needing maintenance
    overdue_maintenance = (
        db.query(Vehicle)
        .filter(Vehicle.next_maintenance_due <= now, Vehicle.is_active == True)
        .count()
    )
    if overdue_maintenance > 0:
        insights.append({
            "type": "warning",
            "category": "fleet",
            "title": "Maintenance Overdue",
            "message": f"{overdue_maintenance} vehicle(s) have overdue maintenance.",
        })

    # Check driver license expiry
    thirty_days = now + datetime.timedelta(days=30)
    expiring_licenses = (
        db.query(Driver)
        .filter(Driver.license_expiry <= thirty_days, Driver.is_active == True)
        .count()
    )
    if expiring_licenses > 0:
        insights.append({
            "type": "warning",
            "category": "compliance",
            "title": "Licenses Expiring Soon",
            "message": f"{expiring_licenses} driver license(s) expiring within 30 days.",
        })

    # Overdue invoices
    overdue_invoices = db.query(Invoice).filter(Invoice.status == "overdue").count()
    if overdue_invoices > 0:
        total_overdue = float(
            db.query(func.coalesce(func.sum(Invoice.total), 0))
            .filter(Invoice.status == "overdue")
            .scalar()
        )
        insights.append({
            "type": "alert",
            "category": "financial",
            "title": "Overdue Invoices",
            "message": f"{overdue_invoices} overdue invoice(s) totaling ${total_overdue:,.2f}.",
        })

    # High-value opportunities closing soon
    next_week = now + datetime.timedelta(days=7)
    closing_soon = (
        db.query(Opportunity)
        .filter(
            Opportunity.expected_close_date <= next_week,
            Opportunity.won_date.is_(None),
            Opportunity.lost_date.is_(None),
        )
        .all()
    )
    if closing_soon:
        total_val = sum(o.value for o in closing_soon)
        insights.append({
            "type": "info",
            "category": "crm",
            "title": "Opportunities Closing Soon",
            "message": f"{len(closing_soon)} opportunity(ies) worth ${total_val:,.2f} expected to close this week.",
        })

    # Shipments at customs
    at_customs = db.query(ShipmentOrder).filter(ShipmentOrder.status == "at_customs").count()
    if at_customs > 0:
        insights.append({
            "type": "info",
            "category": "operations",
            "title": "Shipments at Customs",
            "message": f"{at_customs} shipment(s) currently at customs awaiting clearance.",
        })

    if not insights:
        insights.append({
            "type": "success",
            "category": "system",
            "title": "All Clear",
            "message": "No critical alerts. Operations running smoothly.",
        })

    return {"insights": insights, "generated_at": now.isoformat()}
