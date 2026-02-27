import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, extract
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.financial import Invoice, Expense, FixedCost, PayrollEntry, RevenueEntry
from app.models.fleet import Trip

router = APIRouter(prefix="/api/financial", tags=["Financial Management"])


# --- Schemas ---
class InvoiceCreate(BaseModel):
    invoice_number: str
    client_id: int
    shipment_order_id: int | None = None
    due_date: str
    subtotal: float
    tax_rate: float = 0.16
    currency: str = "USD"
    payment_terms: str = "Net 30"
    notes: str | None = None


class ExpenseCreate(BaseModel):
    category: str
    subcategory: str | None = None
    description: str | None = None
    amount: float
    currency: str = "USD"
    exchange_rate: float = 1.0
    date: str
    trip_id: int | None = None
    vehicle_id: int | None = None
    driver_id: int | None = None
    vendor: str | None = None
    is_tax_deductible: bool = True


class FixedCostCreate(BaseModel):
    name: str
    category: str
    description: str | None = None
    amount: float
    currency: str = "USD"
    frequency: str = "monthly"
    start_date: str
    end_date: str | None = None
    vendor: str | None = None
    contract_number: str | None = None


class RevenueCreate(BaseModel):
    source: str
    description: str | None = None
    amount: float
    currency: str = "USD"
    date: str
    client_id: int | None = None
    invoice_id: int | None = None
    service_category: str | None = None


# --- Invoices ---
@router.get("/invoices")
def list_invoices(
    status: str | None = None,
    client_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(Invoice)
    if status:
        q = q.filter(Invoice.status == status)
    if client_id:
        q = q.filter(Invoice.client_id == client_id)
    return q.order_by(Invoice.issue_date.desc()).offset(skip).limit(limit).all()


@router.post("/invoices")
def create_invoice(data: InvoiceCreate, db: Session = Depends(get_db)):
    inv_data = data.model_dump()
    inv_data["due_date"] = datetime.datetime.fromisoformat(inv_data["due_date"])
    inv_data["tax_amount"] = round(inv_data["subtotal"] * inv_data["tax_rate"], 2)
    inv_data["total"] = round(inv_data["subtotal"] + inv_data["tax_amount"], 2)
    invoice = Invoice(**inv_data)
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice


@router.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return inv


@router.patch("/invoices/{invoice_id}/status")
def update_invoice_status(invoice_id: int, status: str, db: Session = Depends(get_db)):
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    inv.status = status
    if status == "paid":
        inv.paid_date = datetime.datetime.utcnow()
    db.commit()
    db.refresh(inv)
    return inv


# --- Expenses ---
@router.get("/expenses")
def list_expenses(
    category: str | None = None,
    trip_id: int | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(Expense)
    if category:
        q = q.filter(Expense.category == category)
    if trip_id:
        q = q.filter(Expense.trip_id == trip_id)
    if date_from:
        q = q.filter(Expense.date >= datetime.datetime.fromisoformat(date_from))
    if date_to:
        q = q.filter(Expense.date <= datetime.datetime.fromisoformat(date_to))
    return q.order_by(Expense.date.desc()).offset(skip).limit(limit).all()


@router.post("/expenses")
def create_expense(data: ExpenseCreate, db: Session = Depends(get_db)):
    exp_data = data.model_dump()
    exp_data["date"] = datetime.datetime.fromisoformat(exp_data["date"])
    exp_data["amount_usd"] = round(exp_data["amount"] / exp_data["exchange_rate"], 2)
    expense = Expense(**exp_data)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


# --- Fixed Costs ---
@router.get("/fixed-costs")
def list_fixed_costs(active_only: bool = True, db: Session = Depends(get_db)):
    q = db.query(FixedCost)
    if active_only:
        q = q.filter(FixedCost.is_active == True)
    return q.all()


@router.post("/fixed-costs")
def create_fixed_cost(data: FixedCostCreate, db: Session = Depends(get_db)):
    fc_data = data.model_dump()
    fc_data["start_date"] = datetime.datetime.fromisoformat(fc_data["start_date"])
    if fc_data.get("end_date"):
        fc_data["end_date"] = datetime.datetime.fromisoformat(fc_data["end_date"])
    fc = FixedCost(**fc_data)
    db.add(fc)
    db.commit()
    db.refresh(fc)
    return fc


@router.patch("/fixed-costs/{cost_id}")
def update_fixed_cost(cost_id: int, amount: float | None = None, is_active: bool | None = None, db: Session = Depends(get_db)):
    fc = db.query(FixedCost).filter(FixedCost.id == cost_id).first()
    if not fc:
        raise HTTPException(status_code=404, detail="Fixed cost not found")
    if amount is not None:
        fc.amount = amount
    if is_active is not None:
        fc.is_active = is_active
    db.commit()
    db.refresh(fc)
    return fc


# --- Revenue ---
@router.post("/revenue")
def create_revenue(data: RevenueCreate, db: Session = Depends(get_db)):
    rev_data = data.model_dump()
    rev_data["date"] = datetime.datetime.fromisoformat(rev_data["date"])
    rev = RevenueEntry(**rev_data)
    db.add(rev)
    db.commit()
    db.refresh(rev)
    return rev


@router.get("/revenue")
def list_revenue(
    date_from: str | None = None,
    date_to: str | None = None,
    source: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(RevenueEntry)
    if source:
        q = q.filter(RevenueEntry.source == source)
    if date_from:
        q = q.filter(RevenueEntry.date >= datetime.datetime.fromisoformat(date_from))
    if date_to:
        q = q.filter(RevenueEntry.date <= datetime.datetime.fromisoformat(date_to))
    return q.order_by(RevenueEntry.date.desc()).offset(skip).limit(limit).all()


# --- P&L Dashboard ---
@router.get("/dashboard/summary")
def financial_summary(
    period: str = "month",  # month, quarter, year
    db: Session = Depends(get_db),
):
    now = datetime.datetime.utcnow()

    if period == "month":
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    elif period == "quarter":
        quarter_month = ((now.month - 1) // 3) * 3 + 1
        start = now.replace(month=quarter_month, day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)

    # Revenue
    total_revenue = (
        db.query(func.coalesce(func.sum(RevenueEntry.amount), 0))
        .filter(RevenueEntry.date >= start)
        .scalar()
    )

    # Expenses by category
    expense_rows = (
        db.query(Expense.category, func.sum(Expense.amount_usd))
        .filter(Expense.date >= start)
        .group_by(Expense.category)
        .all()
    )
    expenses_by_category = {row[0]: round(row[1], 2) for row in expense_rows}
    total_expenses = sum(expenses_by_category.values())

    # Fixed costs (monthly estimate)
    monthly_fixed = (
        db.query(func.coalesce(func.sum(FixedCost.amount), 0))
        .filter(FixedCost.is_active == True, FixedCost.frequency == "monthly")
        .scalar()
    )

    # Invoice stats
    invoices_paid = (
        db.query(func.coalesce(func.sum(Invoice.total), 0))
        .filter(Invoice.status == "paid", Invoice.paid_date >= start)
        .scalar()
    )
    invoices_outstanding = (
        db.query(func.coalesce(func.sum(Invoice.total), 0))
        .filter(Invoice.status.in_(["sent", "overdue"]))
        .scalar()
    )
    invoices_overdue = (
        db.query(func.coalesce(func.sum(Invoice.total), 0))
        .filter(Invoice.status == "overdue")
        .scalar()
    )

    # Trip-based revenue
    trip_revenue = (
        db.query(func.coalesce(func.sum(Trip.revenue), 0))
        .filter(Trip.status == "delivered", Trip.actual_arrival >= start)
        .scalar()
    )
    trip_costs = (
        db.query(func.coalesce(func.sum(Trip.total_cost), 0))
        .filter(Trip.status == "delivered", Trip.actual_arrival >= start)
        .scalar()
    )

    return {
        "period": period,
        "period_start": start.isoformat(),
        "revenue": {
            "total": round(total_revenue, 2),
            "from_trips": round(trip_revenue, 2),
            "invoices_paid": round(invoices_paid, 2),
        },
        "expenses": {
            "total": round(total_expenses, 2),
            "by_category": expenses_by_category,
            "trip_costs": round(trip_costs, 2),
            "monthly_fixed_costs": round(monthly_fixed, 2),
        },
        "profit": {
            "gross": round(total_revenue - total_expenses, 2),
            "net_estimate": round(total_revenue - total_expenses - monthly_fixed, 2),
        },
        "receivables": {
            "outstanding": round(invoices_outstanding, 2),
            "overdue": round(invoices_overdue, 2),
        },
    }


@router.get("/dashboard/monthly-trend")
def monthly_trend(months: int = 12, db: Session = Depends(get_db)):
    """Get month-over-month revenue and expense trends."""
    results = []
    now = datetime.datetime.utcnow()
    for i in range(months - 1, -1, -1):
        month_date = now - datetime.timedelta(days=i * 30)
        month_start = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if month_date.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1)

        rev = (
            db.query(func.coalesce(func.sum(RevenueEntry.amount), 0))
            .filter(RevenueEntry.date >= month_start, RevenueEntry.date < month_end)
            .scalar()
        )
        exp = (
            db.query(func.coalesce(func.sum(Expense.amount_usd), 0))
            .filter(Expense.date >= month_start, Expense.date < month_end)
            .scalar()
        )
        results.append({
            "month": month_start.strftime("%Y-%m"),
            "revenue": round(rev, 2),
            "expenses": round(exp, 2),
            "profit": round(rev - exp, 2),
        })
    return results
