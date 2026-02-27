import datetime
import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.crm import Client, Contact, Opportunity, PipelineStage, Activity, QuarterlyForecast

router = APIRouter(prefix="/api/crm", tags=["CRM & Pipeline"])


# --- Schemas ---
class ClientCreate(BaseModel):
    company_name: str
    industry: str | None = None
    website: str | None = None
    country: str = "MX"
    state: str | None = None
    city: str | None = None
    address: str | None = None
    tax_id: str | None = None
    client_type: str = "prospect"
    client_tier: str = "standard"
    credit_limit: float = 0
    payment_terms: str = "Net 30"
    preferred_currency: str = "USD"
    primary_service: str | None = None
    upsell_potential: str = "medium"
    lead_source: str | None = None
    notes: str | None = None


class ClientUpdate(BaseModel):
    company_name: str | None = None
    client_type: str | None = None
    client_tier: str | None = None
    credit_limit: float | None = None
    upsell_potential: str | None = None
    monthly_volume: float | None = None
    annual_revenue: float | None = None
    notes: str | None = None


class ContactCreate(BaseModel):
    client_id: int
    first_name: str
    last_name: str
    title: str | None = None
    email: str | None = None
    phone: str | None = None
    is_primary: bool = False
    is_decision_maker: bool = False


class OpportunityCreate(BaseModel):
    title: str
    client_id: int
    stage_id: int
    opportunity_type: str = "new_business"
    service_category: str | None = None
    value: float = 0
    probability: float = 0
    expected_close_date: str | None = None
    expected_close_quarter: str | None = None
    lanes: str | None = None
    estimated_monthly_volume: int = 0
    notes: str | None = None


class OpportunityUpdate(BaseModel):
    stage_id: int | None = None
    value: float | None = None
    probability: float | None = None
    expected_close_date: str | None = None
    expected_close_quarter: str | None = None
    lost_reason: str | None = None
    notes: str | None = None


class ActivityCreate(BaseModel):
    client_id: int
    opportunity_id: int | None = None
    activity_type: str
    subject: str | None = None
    description: str | None = None
    due_date: str | None = None


class PipelineStageCreate(BaseModel):
    name: str
    order: int
    probability: float = 0
    stage_type: str = "acquisition"
    description: str | None = None


# --- Pipeline Stages ---
@router.get("/pipeline-stages")
def list_pipeline_stages(stage_type: str | None = None, db: Session = Depends(get_db)):
    q = db.query(PipelineStage)
    if stage_type:
        q = q.filter(PipelineStage.stage_type == stage_type)
    return q.order_by(PipelineStage.order).all()


@router.post("/pipeline-stages")
def create_pipeline_stage(data: PipelineStageCreate, db: Session = Depends(get_db)):
    stage = PipelineStage(**data.model_dump())
    db.add(stage)
    db.commit()
    db.refresh(stage)
    return stage


@router.post("/pipeline-stages/seed")
def seed_pipeline_stages(db: Session = Depends(get_db)):
    """Seed default bow-tie pipeline stages."""
    existing = db.query(PipelineStage).count()
    if existing > 0:
        return {"message": "Stages already exist", "count": existing}

    stages = [
        # Acquisition funnel (left side of bow-tie)
        PipelineStage(name="Lead", order=1, probability=10, stage_type="acquisition", description="New inbound/outbound lead"),
        PipelineStage(name="Qualified", order=2, probability=25, stage_type="acquisition", description="Lead qualified - has budget, need, timeline"),
        PipelineStage(name="Proposal Sent", order=3, probability=50, stage_type="acquisition", description="Rate quote / proposal delivered"),
        PipelineStage(name="Negotiation", order=4, probability=70, stage_type="acquisition", description="Active negotiation on terms and rates"),
        PipelineStage(name="Closed Won", order=5, probability=100, stage_type="acquisition", description="Deal closed - new customer"),
        PipelineStage(name="Closed Lost", order=6, probability=0, stage_type="acquisition", description="Deal lost"),
        # Expansion (right side of bow-tie)
        PipelineStage(name="Onboarded", order=7, probability=100, stage_type="expansion", description="Customer successfully onboarded"),
        PipelineStage(name="Cross-Sell", order=8, probability=40, stage_type="expansion", description="Opportunity to sell additional service categories"),
        PipelineStage(name="Upsell", order=9, probability=50, stage_type="expansion", description="Opportunity to increase volume or premium services"),
        PipelineStage(name="Advocate", order=10, probability=100, stage_type="expansion", description="Customer actively refers new business"),
    ]
    db.add_all(stages)
    db.commit()
    return {"message": "Seeded 10 bow-tie pipeline stages", "count": 10}


# --- Clients ---
@router.get("/clients")
def list_clients(
    client_type: str | None = None,
    country: str | None = None,
    industry: str | None = None,
    tier: str | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(Client).filter(Client.is_active == True)
    if client_type:
        q = q.filter(Client.client_type == client_type)
    if country:
        q = q.filter(Client.country == country)
    if industry:
        q = q.filter(Client.industry == industry)
    if tier:
        q = q.filter(Client.client_tier == tier)
    if search:
        q = q.filter(Client.company_name.ilike(f"%{search}%"))
    return q.order_by(Client.company_name).offset(skip).limit(limit).all()


@router.post("/clients")
def create_client(data: ClientCreate, db: Session = Depends(get_db)):
    client = Client(**data.model_dump())
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


@router.get("/clients/{client_id}")
def get_client(client_id: int, db: Session = Depends(get_db)):
    c = (
        db.query(Client)
        .options(joinedload(Client.contacts), joinedload(Client.opportunities), joinedload(Client.activities))
        .filter(Client.id == client_id)
        .first()
    )
    if not c:
        raise HTTPException(status_code=404, detail="Client not found")
    return c


@router.patch("/clients/{client_id}")
def update_client(client_id: int, data: ClientUpdate, db: Session = Depends(get_db)):
    c = db.query(Client).filter(Client.id == client_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Client not found")
    for key, val in data.model_dump(exclude_none=True).items():
        setattr(c, key, val)
    db.commit()
    db.refresh(c)
    return c


# --- Contacts ---
@router.post("/contacts")
def create_contact(data: ContactCreate, db: Session = Depends(get_db)):
    contact = Contact(**data.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.get("/clients/{client_id}/contacts")
def list_client_contacts(client_id: int, db: Session = Depends(get_db)):
    return db.query(Contact).filter(Contact.client_id == client_id).all()


# --- Opportunities ---
@router.get("/opportunities")
def list_opportunities(
    stage_id: int | None = None,
    client_id: int | None = None,
    service_category: str | None = None,
    quarter: str | None = None,
    opportunity_type: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(Opportunity)
    if stage_id:
        q = q.filter(Opportunity.stage_id == stage_id)
    if client_id:
        q = q.filter(Opportunity.client_id == client_id)
    if service_category:
        q = q.filter(Opportunity.service_category == service_category)
    if quarter:
        q = q.filter(Opportunity.expected_close_quarter == quarter)
    if opportunity_type:
        q = q.filter(Opportunity.opportunity_type == opportunity_type)
    return q.order_by(Opportunity.created_at.desc()).offset(skip).limit(limit).all()


@router.post("/opportunities")
def create_opportunity(data: OpportunityCreate, db: Session = Depends(get_db)):
    opp_data = data.model_dump()
    if opp_data.get("expected_close_date"):
        opp_data["expected_close_date"] = datetime.datetime.fromisoformat(opp_data["expected_close_date"])
    opp_data["weighted_value"] = round(opp_data["value"] * opp_data["probability"] / 100, 2)
    opp = Opportunity(**opp_data)
    db.add(opp)
    db.commit()
    db.refresh(opp)
    return opp


@router.patch("/opportunities/{opp_id}")
def update_opportunity(opp_id: int, data: OpportunityUpdate, db: Session = Depends(get_db)):
    opp = db.query(Opportunity).filter(Opportunity.id == opp_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    updates = data.model_dump(exclude_none=True)
    if "expected_close_date" in updates:
        updates["expected_close_date"] = datetime.datetime.fromisoformat(updates["expected_close_date"])
    for key, val in updates.items():
        setattr(opp, key, val)
    # Recalculate weighted value
    opp.weighted_value = round(opp.value * opp.probability / 100, 2)
    # Handle won/lost
    stage = db.query(PipelineStage).filter(PipelineStage.id == opp.stage_id).first()
    if stage and stage.name == "Closed Won" and not opp.won_date:
        opp.won_date = datetime.datetime.utcnow()
    if stage and stage.name == "Closed Lost" and not opp.lost_date:
        opp.lost_date = datetime.datetime.utcnow()
    db.commit()
    db.refresh(opp)
    return opp


# --- Activities ---
@router.post("/activities")
def create_activity(data: ActivityCreate, db: Session = Depends(get_db)):
    act_data = data.model_dump()
    if act_data.get("due_date"):
        act_data["due_date"] = datetime.datetime.fromisoformat(act_data["due_date"])
    activity = Activity(**act_data)
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


@router.get("/clients/{client_id}/activities")
def list_client_activities(client_id: int, db: Session = Depends(get_db)):
    return (
        db.query(Activity)
        .filter(Activity.client_id == client_id)
        .order_by(Activity.date.desc())
        .limit(50)
        .all()
    )


# --- Pipeline & Funnel Dashboard ---
@router.get("/dashboard/pipeline")
def pipeline_dashboard(db: Session = Depends(get_db)):
    """Full pipeline overview with bow-tie metrics."""
    stages = db.query(PipelineStage).order_by(PipelineStage.order).all()

    pipeline = []
    for stage in stages:
        opps = db.query(Opportunity).filter(Opportunity.stage_id == stage.id).all()
        total_value = sum(o.value for o in opps)
        weighted_value = sum(o.weighted_value for o in opps)
        pipeline.append({
            "stage_id": stage.id,
            "stage_name": stage.name,
            "stage_type": stage.stage_type,
            "order": stage.order,
            "probability": stage.probability,
            "count": len(opps),
            "total_value": round(total_value, 2),
            "weighted_value": round(weighted_value, 2),
        })

    # Totals
    all_opps = db.query(Opportunity).filter(Opportunity.lost_date.is_(None)).all()
    total_pipeline = sum(o.value for o in all_opps)
    weighted_total = sum(o.weighted_value for o in all_opps)

    return {
        "stages": pipeline,
        "totals": {
            "total_pipeline_value": round(total_pipeline, 2),
            "weighted_pipeline_value": round(weighted_total, 2),
            "total_opportunities": len(all_opps),
        },
    }


@router.get("/dashboard/funnel")
def monthly_funnel(db: Session = Depends(get_db)):
    """Monthly funnel metrics - new leads, conversions, etc."""
    now = datetime.datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    new_leads = (
        db.query(Client)
        .filter(Client.client_type == "prospect", Client.created_at >= month_start)
        .count()
    )
    new_opportunities = (
        db.query(Opportunity).filter(Opportunity.created_at >= month_start).count()
    )
    won_this_month = (
        db.query(Opportunity).filter(Opportunity.won_date >= month_start).all()
    )
    lost_this_month = (
        db.query(Opportunity).filter(Opportunity.lost_date >= month_start).count()
    )

    won_value = sum(o.value for o in won_this_month)

    # Conversion rate
    total_closed = len(won_this_month) + lost_this_month
    conversion_rate = (len(won_this_month) / total_closed * 100) if total_closed > 0 else 0

    return {
        "month": month_start.strftime("%Y-%m"),
        "new_leads": new_leads,
        "new_opportunities": new_opportunities,
        "won": {"count": len(won_this_month), "value": round(won_value, 2)},
        "lost": lost_this_month,
        "conversion_rate": round(conversion_rate, 1),
    }


@router.get("/dashboard/bow-tie")
def bow_tie_analysis(db: Session = Depends(get_db)):
    """Bow-tie model: acquisition left, expansion right."""
    acquisition_stages = db.query(PipelineStage).filter(PipelineStage.stage_type == "acquisition").all()
    expansion_stages = db.query(PipelineStage).filter(PipelineStage.stage_type == "expansion").all()

    def stage_metrics(stages):
        result = []
        for s in stages:
            opps = db.query(Opportunity).filter(Opportunity.stage_id == s.id).all()
            result.append({
                "stage": s.name,
                "count": len(opps),
                "value": round(sum(o.value for o in opps), 2),
                "weighted": round(sum(o.weighted_value for o in opps), 2),
            })
        return result

    # Service breakdown for bow-tie
    service_opps = (
        db.query(Opportunity.service_category, func.count(Opportunity.id), func.sum(Opportunity.value))
        .filter(Opportunity.lost_date.is_(None))
        .group_by(Opportunity.service_category)
        .all()
    )
    services = [
        {"category": row[0] or "unspecified", "count": row[1], "value": round(row[2] or 0, 2)}
        for row in service_opps
    ]

    return {
        "acquisition": stage_metrics(acquisition_stages),
        "expansion": stage_metrics(expansion_stages),
        "by_service": services,
    }


@router.get("/dashboard/quarterly-forecast")
def quarterly_forecast_view(db: Session = Depends(get_db)):
    """Quarterly forecast based on pipeline."""
    now = datetime.datetime.utcnow()
    current_quarter = f"Q{(now.month - 1) // 3 + 1}-{now.year}"

    # Build forecasts for current + next 3 quarters
    quarters = []
    year = now.year
    q = (now.month - 1) // 3 + 1
    for _ in range(4):
        quarter_label = f"Q{q}-{year}"
        opps = (
            db.query(Opportunity)
            .filter(Opportunity.expected_close_quarter == quarter_label, Opportunity.lost_date.is_(None))
            .all()
        )
        total_val = sum(o.value for o in opps)
        weighted_val = sum(o.weighted_value for o in opps)
        committed = sum(o.value for o in opps if o.probability >= 80)
        best_case = sum(o.value for o in opps if o.probability >= 50)

        quarters.append({
            "quarter": quarter_label,
            "opportunities": len(opps),
            "total_pipeline": round(total_val, 2),
            "weighted_value": round(weighted_val, 2),
            "committed": round(committed, 2),
            "best_case": round(best_case, 2),
        })

        q += 1
        if q > 4:
            q = 1
            year += 1

    return {
        "current_quarter": current_quarter,
        "forecasts": quarters,
    }
