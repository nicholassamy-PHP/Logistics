import datetime

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.database import Base


class ServiceCategory(Base):
    __tablename__ = "service_categories"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    # Categories:
    # FTL - Full Truckload
    # LTL - Less Than Truckload
    # OVERSIZE - Oversize/Overweight loads
    # HAZMAT - Hazardous Materials
    # REEFER - Refrigerated/Temperature-controlled
    # SMALL_PKG - Small package / parcel
    # INTERMODAL - Rail + truck
    # LAST_MILE - Last-mile delivery
    # REVERSE - Reverse logistics / returns
    # WAREHOUSE - Warehousing & distribution
    # CUSTOMS - Customs brokerage
    # CROSSDOCK - Cross-docking
    # WHITE_GLOVE - White-glove / high-value
    base_rate_per_km = Column(Float, default=0)
    base_rate_per_kg = Column(Float, default=0)
    requires_special_permit = Column(Boolean, default=False)
    requires_hazmat_cert = Column(Boolean, default=False)
    requires_oversize_permit = Column(Boolean, default=False)
    available_countries = Column(String, default="MX,US,CA")
    is_active = Column(Boolean, default=True)
    company_id = Column(Integer, nullable=True)


class ShipmentOrder(Base):
    __tablename__ = "shipment_orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    service_category_id = Column(Integer, ForeignKey("service_categories.id"), nullable=False)
    status = Column(String, default="pending")
    # pending, confirmed, in_transit, at_customs, delivered, cancelled, returned
    priority = Column(String, default="standard")  # express, priority, standard, economy

    # Origin
    origin_name = Column(String, nullable=False)
    origin_address = Column(Text)
    origin_city = Column(String)
    origin_state = Column(String)
    origin_country = Column(String, nullable=False)
    origin_zip = Column(String)
    origin_lat = Column(Float, nullable=True)
    origin_lng = Column(Float, nullable=True)
    pickup_date = Column(DateTime)
    pickup_window_start = Column(DateTime, nullable=True)
    pickup_window_end = Column(DateTime, nullable=True)

    # Destination
    destination_name = Column(String, nullable=False)
    destination_address = Column(Text)
    destination_city = Column(String)
    destination_state = Column(String)
    destination_country = Column(String, nullable=False)
    destination_zip = Column(String)
    destination_lat = Column(Float, nullable=True)
    destination_lng = Column(Float, nullable=True)
    delivery_date = Column(DateTime)
    delivery_window_start = Column(DateTime, nullable=True)
    delivery_window_end = Column(DateTime, nullable=True)

    # Cargo
    total_weight_kg = Column(Float, default=0)
    total_volume_m3 = Column(Float, default=0)
    total_pieces = Column(Integer, default=0)
    commodity_description = Column(Text)
    hs_code = Column(String, nullable=True)  # Harmonized System code for customs
    is_hazmat = Column(Boolean, default=False)
    hazmat_class = Column(String, nullable=True)
    hazmat_un_number = Column(String, nullable=True)
    is_oversize = Column(Boolean, default=False)
    oversize_dimensions = Column(Text, nullable=True)  # JSON
    temperature_required = Column(Boolean, default=False)
    temperature_min_c = Column(Float, nullable=True)
    temperature_max_c = Column(Float, nullable=True)
    declared_value = Column(Float, default=0)
    insurance_required = Column(Boolean, default=False)

    # Pricing
    freight_charge = Column(Float, default=0)
    fuel_surcharge = Column(Float, default=0)
    accessorial_charges = Column(Float, default=0)
    customs_charges = Column(Float, default=0)
    insurance_charge = Column(Float, default=0)
    total_charge = Column(Float, default=0)
    currency = Column(String, default="USD")

    # Tracking
    tracking_number = Column(String, nullable=True)
    current_lat = Column(Float, nullable=True)
    current_lng = Column(Float, nullable=True)
    estimated_delivery = Column(DateTime, nullable=True)

    # Documents
    bill_of_lading = Column(String, nullable=True)
    commercial_invoice = Column(String, nullable=True)
    packing_list = Column(String, nullable=True)
    certificate_of_origin = Column(String, nullable=True)

    special_instructions = Column(Text)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    client = relationship("Client")
    service_category = relationship("ServiceCategory")
    items = relationship("ShipmentItem", back_populates="shipment_order")
    customs_declarations = relationship("CustomsDeclaration", back_populates="shipment_order")
    border_crossings = relationship("BorderCrossing", back_populates="shipment_order")


class ShipmentItem(Base):
    __tablename__ = "shipment_items"

    id = Column(Integer, primary_key=True, index=True)
    shipment_order_id = Column(Integer, ForeignKey("shipment_orders.id"), nullable=False)
    description = Column(String, nullable=False)
    quantity = Column(Integer, default=1)
    weight_kg = Column(Float)
    length_cm = Column(Float, nullable=True)
    width_cm = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)
    volume_m3 = Column(Float, nullable=True)
    hs_code = Column(String, nullable=True)
    declared_value = Column(Float, default=0)
    country_of_origin = Column(String, nullable=True)
    is_hazmat = Column(Boolean, default=False)
    hazmat_class = Column(String, nullable=True)

    shipment_order = relationship("ShipmentOrder", back_populates="items")


class CustomsDeclaration(Base):
    __tablename__ = "customs_declarations"

    id = Column(Integer, primary_key=True, index=True)
    shipment_order_id = Column(Integer, ForeignKey("shipment_orders.id"), nullable=False)
    declaration_number = Column(String, nullable=False)
    declaration_type = Column(String)  # import, export, in_transit
    customs_office = Column(String)
    broker_name = Column(String)
    broker_id = Column(String)
    status = Column(String, default="pending")  # pending, submitted, under_review, cleared, held, rejected
    filing_date = Column(DateTime)
    clearance_date = Column(DateTime, nullable=True)
    duty_amount = Column(Float, default=0)
    tax_amount = Column(Float, default=0)
    brokerage_fee = Column(Float, default=0)
    total_customs_cost = Column(Float, default=0)
    currency = Column(String, default="USD")
    # USMCA / T-MEC
    usmca_eligible = Column(Boolean, default=False)
    certificate_of_origin = Column(String, nullable=True)
    country_from = Column(String)
    country_to = Column(String)
    notes = Column(Text)

    shipment_order = relationship("ShipmentOrder", back_populates="customs_declarations")


class BorderCrossing(Base):
    __tablename__ = "border_crossings"

    id = Column(Integer, primary_key=True, index=True)
    shipment_order_id = Column(Integer, ForeignKey("shipment_orders.id"), nullable=False)
    crossing_point = Column(String, nullable=False)
    # MX-US: Laredo/Nuevo Laredo, El Paso/Ciudad Juarez, Nogales, Brownsville/Matamoros,
    #         Eagle Pass/Piedras Negras, Otay Mesa/Tijuana, Calexico/Mexicali
    # US-CA: Detroit/Windsor, Buffalo/Fort Erie, Blaine/Surrey, Champlain/Lacolle,
    #         Port Huron/Sarnia, Sweetgrass/Coutts
    border = Column(String)  # MX-US, US-CA
    direction = Column(String)  # northbound, southbound
    scheduled_crossing = Column(DateTime)
    actual_crossing = Column(DateTime, nullable=True)
    wait_time_minutes = Column(Integer, nullable=True)
    inspection_required = Column(Boolean, default=False)
    inspection_type = Column(String, nullable=True)  # primary, secondary, x_ray, physical
    fast_lane_used = Column(Boolean, default=False)
    status = Column(String, default="pending")  # pending, in_queue, crossing, cleared, held
    notes = Column(Text)

    shipment_order = relationship("ShipmentOrder", back_populates="border_crossings")


class ComplianceCertification(Base):
    __tablename__ = "compliance_certifications"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String, nullable=False)  # company, vehicle, driver
    entity_id = Column(Integer, nullable=False)
    certification_type = Column(String, nullable=False)
    # C-TPAT, FAST, TWIC, HAZMAT, DOT, SCT, FMCSA, PIP (Partners in Protection - Canada)
    # ISO_9001, ISO_14001, SmartWay, USMCA_CERTIFIED
    certification_number = Column(String)
    issuing_authority = Column(String)
    country = Column(String)
    issue_date = Column(DateTime)
    expiry_date = Column(DateTime)
    status = Column(String, default="active")  # active, expired, suspended, revoked, pending_renewal
    document_url = Column(String, nullable=True)
    notes = Column(Text)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
