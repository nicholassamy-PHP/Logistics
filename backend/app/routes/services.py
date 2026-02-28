import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.services import (
    ServiceCategory,
    ShipmentOrder,
    ShipmentItem,
    CustomsDeclaration,
    BorderCrossing,
    ComplianceCertification,
)

router = APIRouter(prefix="/api/services", tags=["Services & Shipments"])


# --- Schemas ---
class ServiceCategoryCreate(BaseModel):
    code: str
    name: str
    description: str | None = None
    base_rate_per_km: float = 0
    base_rate_per_kg: float = 0
    requires_special_permit: bool = False
    requires_hazmat_cert: bool = False
    requires_oversize_permit: bool = False
    available_countries: str = "MX,US,CA"


class ShipmentOrderCreate(BaseModel):
    order_number: str
    client_id: int
    service_category_id: int
    priority: str = "standard"
    origin_name: str
    origin_address: str | None = None
    origin_city: str | None = None
    origin_state: str | None = None
    origin_country: str
    origin_zip: str | None = None
    pickup_date: str | None = None
    destination_name: str
    destination_address: str | None = None
    destination_city: str | None = None
    destination_state: str | None = None
    destination_country: str
    destination_zip: str | None = None
    delivery_date: str | None = None
    total_weight_kg: float = 0
    total_volume_m3: float = 0
    total_pieces: int = 0
    commodity_description: str | None = None
    hs_code: str | None = None
    is_hazmat: bool = False
    hazmat_class: str | None = None
    is_oversize: bool = False
    temperature_required: bool = False
    declared_value: float = 0
    freight_charge: float = 0
    fuel_surcharge: float = 0
    special_instructions: str | None = None


class ShipmentStatusUpdate(BaseModel):
    status: str
    current_lat: float | None = None
    current_lng: float | None = None
    estimated_delivery: str | None = None


class CustomsDeclarationCreate(BaseModel):
    shipment_order_id: int
    declaration_number: str
    declaration_type: str
    customs_office: str | None = None
    broker_name: str | None = None
    broker_id: str | None = None
    country_from: str
    country_to: str
    usmca_eligible: bool = False


class BorderCrossingCreate(BaseModel):
    shipment_order_id: int
    crossing_point: str
    border: str
    direction: str
    scheduled_crossing: str
    fast_lane_used: bool = False


class ComplianceCertCreate(BaseModel):
    entity_type: str
    entity_id: int
    certification_type: str
    certification_number: str | None = None
    issuing_authority: str | None = None
    country: str
    issue_date: str
    expiry_date: str


# --- Service Categories ---
@router.get("/categories")
def list_service_categories(db: Session = Depends(get_db)):
    return db.query(ServiceCategory).filter(ServiceCategory.is_active == True).all()


@router.post("/categories")
def create_service_category(data: ServiceCategoryCreate, db: Session = Depends(get_db)):
    cat = ServiceCategory(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.post("/categories/seed")
def seed_service_categories(db: Session = Depends(get_db)):
    """Seed default service categories."""
    existing = db.query(ServiceCategory).count()
    if existing > 0:
        return {"message": "Categories already exist", "count": existing}

    categories = [
        ServiceCategory(code="FTL", name="Full Truckload", description="Door-to-door full truckload service across MX-US-CA corridor", base_rate_per_km=2.50),
        ServiceCategory(code="LTL", name="Less Than Truckload", description="Consolidated LTL shipments with hub-and-spoke network", base_rate_per_km=3.50, base_rate_per_kg=0.15),
        ServiceCategory(code="OVERSIZE", name="Oversize / Overweight", description="Specialized transport for oversize and overweight loads requiring permits and escorts", base_rate_per_km=5.00, requires_special_permit=True, requires_oversize_permit=True),
        ServiceCategory(code="HAZMAT", name="Hazardous Materials", description="DOT/SCT compliant hazmat transportation with trained drivers and equipment", base_rate_per_km=4.50, requires_special_permit=True, requires_hazmat_cert=True),
        ServiceCategory(code="REEFER", name="Refrigerated / Temperature-Controlled", description="Temperature-controlled transport for perishables and pharma", base_rate_per_km=3.80),
        ServiceCategory(code="SMALL_PKG", name="Small Package / Parcel", description="Express and economy small package delivery service across borders", base_rate_per_kg=0.85),
        ServiceCategory(code="INTERMODAL", name="Intermodal (Rail + Truck)", description="Cost-effective intermodal service combining rail and truck", base_rate_per_km=1.80),
        ServiceCategory(code="LAST_MILE", name="Last-Mile Delivery", description="Final-mile delivery to end consumers or retail locations", base_rate_per_km=4.00),
        ServiceCategory(code="REVERSE", name="Reverse Logistics", description="Returns management, product recalls, and reverse supply chain", base_rate_per_km=3.00),
        ServiceCategory(code="WAREHOUSE", name="Warehousing & Distribution", description="Cross-border warehouse and distribution center services"),
        ServiceCategory(code="CUSTOMS", name="Customs Brokerage", description="Licensed customs brokerage for MX-US and US-CA borders"),
        ServiceCategory(code="CROSSDOCK", name="Cross-Docking", description="Cross-dock and transload services at border facilities"),
        ServiceCategory(code="WHITE_GLOVE", name="White-Glove / High-Value", description="Premium handling for high-value, fragile, or sensitive shipments", base_rate_per_km=6.00),
    ]
    db.add_all(categories)
    db.commit()
    return {"message": f"Seeded {len(categories)} service categories", "count": len(categories)}


# --- Shipment Orders ---
@router.get("/shipments")
def list_shipments(
    status: str | None = None,
    client_id: int | None = None,
    service_category_id: int | None = None,
    origin_country: str | None = None,
    destination_country: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(ShipmentOrder)
    if status:
        q = q.filter(ShipmentOrder.status == status)
    if client_id:
        q = q.filter(ShipmentOrder.client_id == client_id)
    if service_category_id:
        q = q.filter(ShipmentOrder.service_category_id == service_category_id)
    if origin_country:
        q = q.filter(ShipmentOrder.origin_country == origin_country)
    if destination_country:
        q = q.filter(ShipmentOrder.destination_country == destination_country)
    return q.order_by(ShipmentOrder.created_at.desc()).offset(skip).limit(limit).all()


@router.post("/shipments")
def create_shipment(data: ShipmentOrderCreate, db: Session = Depends(get_db)):
    s_data = data.model_dump()
    if s_data.get("pickup_date"):
        s_data["pickup_date"] = datetime.datetime.fromisoformat(s_data["pickup_date"])
    if s_data.get("delivery_date"):
        s_data["delivery_date"] = datetime.datetime.fromisoformat(s_data["delivery_date"])
    s_data["total_charge"] = (
        s_data.get("freight_charge", 0)
        + s_data.get("fuel_surcharge", 0)
    )
    shipment = ShipmentOrder(**s_data)
    db.add(shipment)
    db.commit()
    db.refresh(shipment)
    return shipment


@router.get("/shipments/{shipment_id}")
def get_shipment(shipment_id: int, db: Session = Depends(get_db)):
    s = (
        db.query(ShipmentOrder)
        .options(
            joinedload(ShipmentOrder.client),
            joinedload(ShipmentOrder.service_category),
            joinedload(ShipmentOrder.items),
            joinedload(ShipmentOrder.customs_declarations),
            joinedload(ShipmentOrder.border_crossings),
        )
        .filter(ShipmentOrder.id == shipment_id)
        .first()
    )
    if not s:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return s


@router.patch("/shipments/{shipment_id}/status")
def update_shipment_status(shipment_id: int, data: ShipmentStatusUpdate, db: Session = Depends(get_db)):
    s = db.query(ShipmentOrder).filter(ShipmentOrder.id == shipment_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Shipment not found")
    s.status = data.status
    if data.current_lat is not None:
        s.current_lat = data.current_lat
    if data.current_lng is not None:
        s.current_lng = data.current_lng
    if data.estimated_delivery:
        s.estimated_delivery = datetime.datetime.fromisoformat(data.estimated_delivery)
    db.commit()
    db.refresh(s)
    return s


# --- Customs ---
@router.post("/customs-declarations")
def create_customs_declaration(data: CustomsDeclarationCreate, db: Session = Depends(get_db)):
    decl = CustomsDeclaration(**data.model_dump())
    db.add(decl)
    db.commit()
    db.refresh(decl)
    return decl


@router.patch("/customs-declarations/{decl_id}/status")
def update_customs_status(decl_id: int, status: str, db: Session = Depends(get_db)):
    decl = db.query(CustomsDeclaration).filter(CustomsDeclaration.id == decl_id).first()
    if not decl:
        raise HTTPException(status_code=404, detail="Declaration not found")
    decl.status = status
    if status == "cleared":
        decl.clearance_date = datetime.datetime.utcnow()
    db.commit()
    db.refresh(decl)
    return decl


# --- Border Crossings ---
@router.post("/border-crossings")
def create_border_crossing(data: BorderCrossingCreate, db: Session = Depends(get_db)):
    bc_data = data.model_dump()
    bc_data["scheduled_crossing"] = datetime.datetime.fromisoformat(bc_data["scheduled_crossing"])
    bc = BorderCrossing(**bc_data)
    db.add(bc)
    db.commit()
    db.refresh(bc)
    return bc


@router.patch("/border-crossings/{bc_id}")
def update_border_crossing(
    bc_id: int,
    status: str | None = None,
    wait_time_minutes: int | None = None,
    actual_crossing: str | None = None,
    db: Session = Depends(get_db),
):
    bc = db.query(BorderCrossing).filter(BorderCrossing.id == bc_id).first()
    if not bc:
        raise HTTPException(status_code=404, detail="Border crossing not found")
    if status:
        bc.status = status
    if wait_time_minutes is not None:
        bc.wait_time_minutes = wait_time_minutes
    if actual_crossing:
        bc.actual_crossing = datetime.datetime.fromisoformat(actual_crossing)
    db.commit()
    db.refresh(bc)
    return bc


# --- Compliance ---
@router.get("/compliance")
def list_certifications(
    entity_type: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(ComplianceCertification)
    if entity_type:
        q = q.filter(ComplianceCertification.entity_type == entity_type)
    if status:
        q = q.filter(ComplianceCertification.status == status)
    return q.all()


@router.post("/compliance")
def create_certification(data: ComplianceCertCreate, db: Session = Depends(get_db)):
    c_data = data.model_dump()
    c_data["issue_date"] = datetime.datetime.fromisoformat(c_data["issue_date"])
    c_data["expiry_date"] = datetime.datetime.fromisoformat(c_data["expiry_date"])
    cert = ComplianceCertification(**c_data)
    db.add(cert)
    db.commit()
    db.refresh(cert)
    return cert


@router.get("/compliance/expiring")
def expiring_certifications(days: int = 30, db: Session = Depends(get_db)):
    """Get certifications expiring within N days."""
    threshold = datetime.datetime.utcnow() + datetime.timedelta(days=days)
    return (
        db.query(ComplianceCertification)
        .filter(
            ComplianceCertification.status == "active",
            ComplianceCertification.expiry_date <= threshold,
        )
        .order_by(ComplianceCertification.expiry_date)
        .all()
    )


# --- Corridor Analytics ---
@router.get("/analytics/corridor")
def corridor_analytics(db: Session = Depends(get_db)):
    """MX-US-CA corridor analytics."""
    # Shipments by route
    routes = (
        db.query(
            ShipmentOrder.origin_country,
            ShipmentOrder.destination_country,
            func.count(ShipmentOrder.id),
            func.sum(ShipmentOrder.total_charge),
        )
        .group_by(ShipmentOrder.origin_country, ShipmentOrder.destination_country)
        .all()
    )

    # By service type
    by_service = (
        db.query(
            ServiceCategory.name,
            func.count(ShipmentOrder.id),
            func.sum(ShipmentOrder.total_charge),
        )
        .join(ServiceCategory, ShipmentOrder.service_category_id == ServiceCategory.id)
        .group_by(ServiceCategory.name)
        .all()
    )

    # Border crossing stats
    crossings = (
        db.query(
            BorderCrossing.crossing_point,
            func.count(BorderCrossing.id),
            func.avg(BorderCrossing.wait_time_minutes),
        )
        .group_by(BorderCrossing.crossing_point)
        .all()
    )

    return {
        "routes": [
            {"from": r[0], "to": r[1], "shipments": r[2], "revenue": round(r[3] or 0, 2)}
            for r in routes
        ],
        "by_service": [
            {"service": s[0], "shipments": s[1], "revenue": round(s[2] or 0, 2)}
            for s in by_service
        ],
        "border_crossings": [
            {"crossing": c[0], "count": c[1], "avg_wait_minutes": round(c[2] or 0, 1)}
            for c in crossings
        ],
    }
