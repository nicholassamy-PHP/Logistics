import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, nullable=False)
    industry = Column(String)
    # manufacturing, agriculture, automotive, pharma, retail, mining, oil_gas, construction, food_bev
    website = Column(String, nullable=True)
    country = Column(String)  # MX, US, CA
    state = Column(String)
    city = Column(String)
    address = Column(Text)
    tax_id = Column(String, nullable=True)  # RFC (MX), EIN (US), BN (CA)
    client_type = Column(String, default="prospect")  # prospect, active, inactive, churned
    client_tier = Column(String, default="standard")  # enterprise, premium, standard, small
    credit_limit = Column(Float, default=0)
    payment_terms = Column(String, default="Net 30")
    preferred_currency = Column(String, default="USD")
    # Bow-tie model fields
    primary_service = Column(String)  # inland, specialized, small_package, warehousing, customs
    cross_sell_services = Column(Text)  # JSON array of additional services
    upsell_potential = Column(String)  # high, medium, low
    lifetime_value = Column(Float, default=0)
    monthly_volume = Column(Float, default=0)  # Average monthly shipments
    annual_revenue = Column(Float, default=0)
    # Acquisition
    lead_source = Column(String)  # referral, website, cold_call, trade_show, partner
    assigned_sales_rep = Column(Integer, ForeignKey("users.id"), nullable=True)
    notes = Column(Text)
    company_id = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    contacts = relationship("Contact", back_populates="client")
    opportunities = relationship("Opportunity", back_populates="client")
    activities = relationship("Activity", back_populates="client")


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    title = Column(String)
    email = Column(String)
    phone = Column(String)
    is_primary = Column(Boolean, default=False)
    is_decision_maker = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    client = relationship("Client", back_populates="contacts")


class PipelineStage(Base):
    __tablename__ = "pipeline_stages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    order = Column(Integer, nullable=False)
    probability = Column(Float, default=0)  # 0-100
    stage_type = Column(String, default="acquisition")
    # Bow-tie stages: acquisition, expansion, retention
    # acquisition: lead, qualified, proposal, negotiation, closed_won, closed_lost
    # expansion: onboarded, cross_sell, upsell, advocate
    description = Column(Text)
    company_id = Column(Integer, nullable=True)


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    stage_id = Column(Integer, ForeignKey("pipeline_stages.id"), nullable=False)
    opportunity_type = Column(String, default="new_business")
    # new_business, cross_sell, upsell, renewal
    service_category = Column(String)
    # inland, specialized_oversize, specialized_hazmat, small_package, warehousing, customs_brokerage
    # full_truckload, less_than_truckload, intermodal, last_mile, reverse_logistics
    value = Column(Float, default=0)
    currency = Column(String, default="USD")
    probability = Column(Float, default=0)  # 0-100
    weighted_value = Column(Float, default=0)  # value * probability / 100
    expected_close_date = Column(DateTime)
    expected_close_quarter = Column(String)  # Q1-2025, Q2-2025, etc.
    lanes = Column(Text)  # JSON: origin-destination lanes e.g. "Monterrey-Dallas"
    estimated_monthly_volume = Column(Integer, default=0)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    lost_reason = Column(String, nullable=True)
    won_date = Column(DateTime, nullable=True)
    lost_date = Column(DateTime, nullable=True)
    notes = Column(Text)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    client = relationship("Client", back_populates="opportunities")
    stage = relationship("PipelineStage")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id"), nullable=True)
    activity_type = Column(String, nullable=False)  # call, email, meeting, note, task
    subject = Column(String)
    description = Column(Text)
    date = Column(DateTime, default=datetime.datetime.utcnow)
    due_date = Column(DateTime, nullable=True)
    completed = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    client = relationship("Client", back_populates="activities")


class QuarterlyForecast(Base):
    __tablename__ = "quarterly_forecasts"

    id = Column(Integer, primary_key=True, index=True)
    quarter = Column(String, nullable=False)  # Q1-2025, Q2-2025
    year = Column(Integer, nullable=False)
    # Pipeline metrics
    total_pipeline_value = Column(Float, default=0)
    weighted_pipeline_value = Column(Float, default=0)
    committed_value = Column(Float, default=0)  # High-confidence deals
    best_case_value = Column(Float, default=0)
    # Actuals
    closed_won_value = Column(Float, default=0)
    closed_lost_value = Column(Float, default=0)
    # By service
    inland_pipeline = Column(Float, default=0)
    specialized_pipeline = Column(Float, default=0)
    small_package_pipeline = Column(Float, default=0)
    other_services_pipeline = Column(Float, default=0)
    # By region
    mexico_pipeline = Column(Float, default=0)
    usa_pipeline = Column(Float, default=0)
    canada_pipeline = Column(Float, default=0)
    cross_border_pipeline = Column(Float, default=0)
    notes = Column(Text)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
