import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, unique=True, nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    shipment_order_id = Column(Integer, ForeignKey("shipment_orders.id"), nullable=True)
    status = Column(String, default="draft")  # draft, sent, paid, overdue, cancelled
    issue_date = Column(DateTime, default=datetime.datetime.utcnow)
    due_date = Column(DateTime)
    subtotal = Column(Float, default=0)
    tax_rate = Column(Float, default=0.16)  # Mexico IVA 16%
    tax_amount = Column(Float, default=0)
    total = Column(Float, default=0)
    currency = Column(String, default="USD")
    exchange_rate = Column(Float, default=1.0)
    payment_terms = Column(String, default="Net 30")
    payment_method = Column(String, nullable=True)
    paid_date = Column(DateTime, nullable=True)
    notes = Column(Text)
    cfdi_uuid = Column(String, nullable=True)  # Mexican e-invoice UUID
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    client = relationship("Client")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, nullable=False)
    # fuel, tolls, food, lodging, maintenance, insurance, permits, customs, brokerage, other
    subcategory = Column(String, nullable=True)
    description = Column(Text)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    exchange_rate = Column(Float, default=1.0)
    amount_usd = Column(Float)  # Normalized to USD
    date = Column(DateTime, nullable=False)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    vendor = Column(String, nullable=True)
    receipt_url = Column(String, nullable=True)
    is_tax_deductible = Column(Boolean, default=True)
    approved = Column(Boolean, default=False)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class FixedCost(Base):
    __tablename__ = "fixed_costs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    # rent, insurance, salaries, permits, software, leases, loan_payments, utilities
    description = Column(Text)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    frequency = Column(String, default="monthly")  # weekly, biweekly, monthly, quarterly, annual
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=True)
    auto_renew = Column(Boolean, default=True)
    vendor = Column(String, nullable=True)
    contract_number = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class PayrollEntry(Base):
    __tablename__ = "payroll_entries"

    id = Column(Integer, primary_key=True, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    employee_name = Column(String, nullable=False)
    pay_period_start = Column(DateTime, nullable=False)
    pay_period_end = Column(DateTime, nullable=False)
    base_pay = Column(Float, default=0)
    overtime_pay = Column(Float, default=0)
    per_diem = Column(Float, default=0)
    bonuses = Column(Float, default=0)
    deductions = Column(Float, default=0)
    net_pay = Column(Float, default=0)
    currency = Column(String, default="USD")
    status = Column(String, default="pending")  # pending, approved, paid
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class RevenueEntry(Base):
    __tablename__ = "revenue_entries"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)  # freight, storage, customs_brokerage, consulting, other
    description = Column(Text)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    date = Column(DateTime, nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=True)
    service_category = Column(String, nullable=True)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
