"""Seed script to populate demo data for the LogiTrack Americas platform."""
import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine, Base
from app.models import *

Base.metadata.create_all(bind=engine)
db = SessionLocal()


def seed():
    # --- Service Categories ---
    if db.query(ServiceCategory).count() == 0:
        categories = [
            ServiceCategory(code="FTL", name="Full Truckload", description="Door-to-door full truckload", base_rate_per_km=2.50),
            ServiceCategory(code="LTL", name="Less Than Truckload", description="Consolidated LTL", base_rate_per_km=3.50, base_rate_per_kg=0.15),
            ServiceCategory(code="OVERSIZE", name="Oversize / Overweight", description="Specialized oversize transport", base_rate_per_km=5.00, requires_special_permit=True, requires_oversize_permit=True),
            ServiceCategory(code="HAZMAT", name="Hazardous Materials", description="DOT/SCT hazmat transport", base_rate_per_km=4.50, requires_special_permit=True, requires_hazmat_cert=True),
            ServiceCategory(code="REEFER", name="Refrigerated", description="Temperature-controlled", base_rate_per_km=3.80),
            ServiceCategory(code="SMALL_PKG", name="Small Package", description="Small parcel cross-border", base_rate_per_kg=0.85),
            ServiceCategory(code="INTERMODAL", name="Intermodal", description="Rail + truck", base_rate_per_km=1.80),
            ServiceCategory(code="LAST_MILE", name="Last-Mile Delivery", description="Final-mile delivery", base_rate_per_km=4.00),
            ServiceCategory(code="REVERSE", name="Reverse Logistics", description="Returns management", base_rate_per_km=3.00),
            ServiceCategory(code="WAREHOUSE", name="Warehousing", description="Cross-border warehousing"),
            ServiceCategory(code="CUSTOMS", name="Customs Brokerage", description="Licensed customs brokerage"),
            ServiceCategory(code="CROSSDOCK", name="Cross-Docking", description="Transload at border"),
            ServiceCategory(code="WHITE_GLOVE", name="White-Glove", description="Premium handling", base_rate_per_km=6.00),
        ]
        db.add_all(categories)
        db.commit()
        print(f"Seeded {len(categories)} service categories")

    # --- Pipeline Stages (Bow-Tie) ---
    if db.query(PipelineStage).count() == 0:
        stages = [
            PipelineStage(name="Lead", order=1, probability=10, stage_type="acquisition"),
            PipelineStage(name="Qualified", order=2, probability=25, stage_type="acquisition"),
            PipelineStage(name="Proposal Sent", order=3, probability=50, stage_type="acquisition"),
            PipelineStage(name="Negotiation", order=4, probability=70, stage_type="acquisition"),
            PipelineStage(name="Closed Won", order=5, probability=100, stage_type="acquisition"),
            PipelineStage(name="Closed Lost", order=6, probability=0, stage_type="acquisition"),
            PipelineStage(name="Onboarded", order=7, probability=100, stage_type="expansion"),
            PipelineStage(name="Cross-Sell", order=8, probability=40, stage_type="expansion"),
            PipelineStage(name="Upsell", order=9, probability=50, stage_type="expansion"),
            PipelineStage(name="Advocate", order=10, probability=100, stage_type="expansion"),
        ]
        db.add_all(stages)
        db.commit()
        print("Seeded 10 bow-tie pipeline stages")

    # --- Demo Vehicles ---
    if db.query(Vehicle).count() == 0:
        vehicles = [
            Vehicle(unit_number="TRK-001", plate_number="ABC-123", plate_country="MX", vehicle_type="dry_van", make="Kenworth", model="T680", year=2023, status="available", fuel_type="diesel", fuel_capacity_liters=400, max_weight_kg=20000, current_lat=25.6866, current_lng=-100.3161, us_dot_number="3456789", ctpat_certified=True),
            Vehicle(unit_number="TRK-002", plate_number="XYZ-789", plate_country="MX", vehicle_type="refrigerated", make="Freightliner", model="Cascadia", year=2024, status="in_transit", fuel_type="diesel", fuel_capacity_liters=450, max_weight_kg=18000, current_lat=27.5036, current_lng=-99.5075, ctpat_certified=True),
            Vehicle(unit_number="TRK-003", plate_number="DEF-456", plate_country="US", vehicle_type="flatbed", make="Peterbilt", model="579", year=2022, status="available", fuel_type="diesel", fuel_capacity_liters=380, max_weight_kg=22000, current_lat=29.4241, current_lng=-98.4936, oversize_permitted=True),
            Vehicle(unit_number="TRK-004", plate_number="GHI-012", plate_country="MX", vehicle_type="hazmat", make="Volvo", model="VNL860", year=2024, status="in_transit", fuel_type="diesel", fuel_capacity_liters=420, max_weight_kg=19000, current_lat=31.7619, current_lng=-106.4850, hazmat_certified=True),
            Vehicle(unit_number="VAN-001", plate_number="JKL-345", plate_country="US", vehicle_type="small_package_van", make="Mercedes", model="Sprinter", year=2025, status="available", fuel_type="diesel", fuel_capacity_liters=75, max_weight_kg=3000, current_lat=32.7157, current_lng=-117.1611),
        ]
        db.add_all(vehicles)
        db.commit()
        print(f"Seeded {len(vehicles)} demo vehicles")

    # --- Demo Drivers ---
    if db.query(Driver).count() == 0:
        drivers = [
            Driver(employee_id="DRV-001", first_name="Carlos", last_name="Mendoza", nationality="MX", license_number="LIC-MX-001", license_country="MX", license_class="Federal", hazmat_endorsement=True, daily_rate=180, per_diem_rate=50, home_base="Monterrey", status="available", phone="+52-81-1234-5678"),
            Driver(employee_id="DRV-002", first_name="Miguel", last_name="Torres", nationality="MX", license_number="LIC-MX-002", license_country="MX", license_class="Federal", daily_rate=160, per_diem_rate=45, home_base="Guadalajara", status="on_trip", phone="+52-33-9876-5432"),
            Driver(employee_id="DRV-003", first_name="James", last_name="Wilson", nationality="US", license_number="CDL-TX-003", license_country="US", license_class="CDL-A", hazmat_endorsement=True, daily_rate=220, per_diem_rate=65, home_base="Laredo, TX", status="available"),
            Driver(employee_id="DRV-004", first_name="Roberto", last_name="Garcia", nationality="MX", license_number="LIC-MX-004", license_country="MX", license_class="Federal", daily_rate=170, per_diem_rate=50, home_base="Ciudad Juarez", status="on_trip"),
        ]
        db.add_all(drivers)
        db.commit()
        print(f"Seeded {len(drivers)} demo drivers")

    # --- Demo Clients ---
    if db.query(Client).count() == 0:
        clients = [
            Client(company_name="AutoParts MX", industry="automotive", country="MX", state="Nuevo Leon", city="Monterrey", client_type="active", client_tier="enterprise", primary_service="inland", upsell_potential="high", annual_revenue=450000, monthly_volume=35, lead_source="referral"),
            Client(company_name="FreshFoods International", industry="food_bev", country="US", state="Texas", city="San Antonio", client_type="active", client_tier="premium", primary_service="inland", upsell_potential="medium", annual_revenue=280000, monthly_volume=20, lead_source="trade_show"),
            Client(company_name="ChemTech Industries", industry="manufacturing", country="MX", state="Chihuahua", city="Ciudad Juarez", client_type="active", client_tier="enterprise", primary_service="inland", upsell_potential="high", annual_revenue=600000, monthly_volume=45, lead_source="cold_call"),
            Client(company_name="Maple Leaf Distributing", industry="retail", country="CA", state="Ontario", city="Toronto", client_type="prospect", client_tier="premium", primary_service="inland", upsell_potential="high", lead_source="website"),
            Client(company_name="TechnoWare Solutions", industry="manufacturing", country="US", state="California", city="Los Angeles", client_type="prospect", client_tier="standard", primary_service="small_package", upsell_potential="medium", lead_source="website"),
            Client(company_name="Minera del Norte", industry="mining", country="MX", state="Sonora", city="Hermosillo", client_type="active", client_tier="enterprise", primary_service="inland", upsell_potential="medium", annual_revenue=520000, monthly_volume=30, lead_source="partner"),
            Client(company_name="Prairie Farms Canada", industry="agriculture", country="CA", state="Alberta", city="Calgary", client_type="prospect", client_tier="standard", primary_service="inland", upsell_potential="low", lead_source="trade_show"),
            Client(company_name="PharmaVida", industry="pharma", country="MX", state="Jalisco", city="Guadalajara", client_type="active", client_tier="premium", primary_service="inland", upsell_potential="high", annual_revenue=380000, monthly_volume=15, lead_source="referral"),
        ]
        db.add_all(clients)
        db.commit()
        print(f"Seeded {len(clients)} demo clients")

    # --- Demo Opportunities ---
    if db.query(Opportunity).count() == 0:
        now = datetime.datetime.utcnow()
        opps = [
            Opportunity(title="AutoParts MX - Oversize transport expansion", client_id=1, stage_id=4, opportunity_type="cross_sell", service_category="specialized_oversize", value=120000, probability=70, weighted_value=84000, expected_close_quarter=f"Q{(now.month-1)//3+1}-{now.year}", estimated_monthly_volume=5),
            Opportunity(title="FreshFoods - Reefer lanes MX to US", client_id=2, stage_id=3, opportunity_type="upsell", service_category="inland", value=85000, probability=50, weighted_value=42500, expected_close_quarter=f"Q{(now.month-1)//3+1}-{now.year}", lanes="Guadalajara-San Antonio"),
            Opportunity(title="ChemTech - Hazmat corridor expansion", client_id=3, stage_id=4, opportunity_type="upsell", service_category="specialized_hazmat", value=200000, probability=65, weighted_value=130000, expected_close_quarter=f"Q{(now.month-1)//3+1}-{now.year}"),
            Opportunity(title="Maple Leaf - New FTL contract MX-CA", client_id=4, stage_id=2, opportunity_type="new_business", service_category="inland", value=350000, probability=25, weighted_value=87500, expected_close_quarter=f"Q{min((now.month-1)//3+2,4)}-{now.year}", lanes="Monterrey-Toronto"),
            Opportunity(title="TechnoWare - Small package cross-border", client_id=5, stage_id=1, opportunity_type="new_business", service_category="small_package", value=45000, probability=10, weighted_value=4500, expected_close_quarter=f"Q{min((now.month-1)//3+2,4)}-{now.year}"),
            Opportunity(title="Minera del Norte - Intermodal pilot", client_id=6, stage_id=3, opportunity_type="cross_sell", service_category="intermodal", value=175000, probability=50, weighted_value=87500, expected_close_quarter=f"Q{(now.month-1)//3+1}-{now.year}"),
            Opportunity(title="PharmaVida - Temperature-controlled lanes", client_id=8, stage_id=2, opportunity_type="upsell", service_category="inland", value=95000, probability=30, weighted_value=28500, expected_close_quarter=f"Q{min((now.month-1)//3+2,4)}-{now.year}", lanes="Guadalajara-Dallas"),
        ]
        db.add_all(opps)
        db.commit()
        print(f"Seeded {len(opps)} demo opportunities")

    # --- Demo Fixed Costs ---
    if db.query(FixedCost).count() == 0:
        costs = [
            FixedCost(name="Office Lease - Monterrey HQ", category="rent", amount=4500, frequency="monthly", start_date=datetime.datetime(2024, 1, 1)),
            FixedCost(name="Office Lease - Laredo Ops", category="rent", amount=3200, frequency="monthly", start_date=datetime.datetime(2024, 1, 1)),
            FixedCost(name="Fleet Insurance Premium", category="insurance", amount=12000, frequency="monthly", start_date=datetime.datetime(2024, 1, 1)),
            FixedCost(name="TMS Software License", category="software", amount=1800, frequency="monthly", start_date=datetime.datetime(2024, 6, 1)),
            FixedCost(name="GPS Tracking Subscription", category="software", amount=950, frequency="monthly", start_date=datetime.datetime(2024, 3, 1)),
            FixedCost(name="Customs Broker Retainer", category="permits", amount=2500, frequency="monthly", start_date=datetime.datetime(2024, 1, 1)),
            FixedCost(name="FMCSA Operating Authority", category="permits", amount=300, frequency="annual", start_date=datetime.datetime(2024, 1, 1)),
            FixedCost(name="C-TPAT Annual Fee", category="permits", amount=500, frequency="annual", start_date=datetime.datetime(2024, 1, 1)),
        ]
        db.add_all(costs)
        db.commit()
        print(f"Seeded {len(costs)} demo fixed costs")

    print("\nSeed complete!")


if __name__ == "__main__":
    seed()
    db.close()
