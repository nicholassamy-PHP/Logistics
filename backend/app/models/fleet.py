import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Enum,
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class VehicleType(str, enum.Enum):
    DRY_VAN = "dry_van"
    FLATBED = "flatbed"
    REEFER = "refrigerated"
    TANKER = "tanker"
    LOWBOY = "lowboy"
    STEP_DECK = "step_deck"
    OVERSIZE = "oversize"
    HAZMAT = "hazmat"
    SMALL_PACKAGE = "small_package_van"
    INTERMODAL = "intermodal"


class VehicleStatus(str, enum.Enum):
    AVAILABLE = "available"
    IN_TRANSIT = "in_transit"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"
    AT_BORDER = "at_border"
    LOADING = "loading"
    UNLOADING = "unloading"


class TripStatus(str, enum.Enum):
    PLANNED = "planned"
    DISPATCHED = "dispatched"
    IN_TRANSIT = "in_transit"
    AT_BORDER = "at_border"
    CUSTOMS_HOLD = "customs_hold"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    unit_number = Column(String, unique=True, nullable=False)
    plate_number = Column(String, nullable=False)
    plate_country = Column(String, default="MX")  # MX, US, CA
    vehicle_type = Column(String, nullable=False)
    make = Column(String)
    model = Column(String)
    year = Column(Integer)
    vin = Column(String, unique=True)
    status = Column(String, default=VehicleStatus.AVAILABLE.value)
    current_lat = Column(Float, nullable=True)
    current_lng = Column(Float, nullable=True)
    current_location_name = Column(String, nullable=True)
    max_weight_kg = Column(Float)
    max_volume_m3 = Column(Float)
    fuel_type = Column(String, default="diesel")  # diesel, gasoline, natural_gas, electric
    fuel_capacity_liters = Column(Float)
    odometer_km = Column(Float, default=0)
    insurance_policy = Column(String)
    insurance_expiry = Column(DateTime)
    last_maintenance = Column(DateTime)
    next_maintenance_due = Column(DateTime)
    # Cross-border docs
    us_dot_number = Column(String, nullable=True)
    mc_number = Column(String, nullable=True)
    scac_code = Column(String, nullable=True)
    fast_card_id = Column(String, nullable=True)
    ctpat_certified = Column(Boolean, default=False)
    hazmat_certified = Column(Boolean, default=False)
    oversize_permitted = Column(Boolean, default=False)
    company_id = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    trips = relationship("Trip", back_populates="vehicle")
    maintenance_records = relationship("MaintenanceRecord", back_populates="vehicle")
    gps_pings = relationship("GPSPing", back_populates="vehicle")


class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String, unique=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String)
    phone = Column(String)
    nationality = Column(String)  # MX, US, CA
    license_number = Column(String, nullable=False)
    license_country = Column(String, nullable=False)
    license_expiry = Column(DateTime)
    license_class = Column(String)  # CDL-A, CDL-B, etc.
    hazmat_endorsement = Column(Boolean, default=False)
    tanker_endorsement = Column(Boolean, default=False)
    doubles_triples_endorsement = Column(Boolean, default=False)
    twic_card = Column(String, nullable=True)  # Transportation Worker ID
    fast_card = Column(String, nullable=True)  # Free and Secure Trade
    passport_number = Column(String, nullable=True)
    visa_type = Column(String, nullable=True)
    visa_expiry = Column(DateTime, nullable=True)
    medical_cert_expiry = Column(DateTime)
    daily_rate = Column(Float, default=0)
    per_diem_rate = Column(Float, default=0)
    status = Column(String, default="available")  # available, on_trip, resting, off_duty
    total_hours_this_week = Column(Float, default=0)
    total_hours_this_cycle = Column(Float, default=0)  # HOS 70/8 or 60/7
    home_base = Column(String)
    current_lat = Column(Float, nullable=True)
    current_lng = Column(Float, nullable=True)
    company_id = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    trips = relationship("Trip", back_populates="driver")


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    trip_number = Column(String, unique=True, nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=False)
    shipment_order_id = Column(Integer, ForeignKey("shipment_orders.id"), nullable=True)
    status = Column(String, default=TripStatus.PLANNED.value)

    # Route
    origin_name = Column(String, nullable=False)
    origin_lat = Column(Float)
    origin_lng = Column(Float)
    origin_country = Column(String)  # MX, US, CA
    destination_name = Column(String, nullable=False)
    destination_lat = Column(Float)
    destination_lng = Column(Float)
    destination_country = Column(String)
    planned_route = Column(Text)  # JSON of waypoints
    actual_route = Column(Text)  # JSON of actual path
    distance_km = Column(Float)
    estimated_duration_hours = Column(Float)

    # Times
    scheduled_departure = Column(DateTime)
    actual_departure = Column(DateTime, nullable=True)
    scheduled_arrival = Column(DateTime)
    actual_arrival = Column(DateTime, nullable=True)
    estimated_border_crossing_time = Column(DateTime, nullable=True)
    actual_border_crossing_time = Column(DateTime, nullable=True)

    # Costs
    fuel_cost = Column(Float, default=0)
    toll_cost = Column(Float, default=0)
    food_allowance = Column(Float, default=0)
    lodging_cost = Column(Float, default=0)
    border_fees = Column(Float, default=0)
    other_expenses = Column(Float, default=0)
    total_cost = Column(Float, default=0)
    revenue = Column(Float, default=0)

    # Border crossing
    border_crossing_point = Column(String, nullable=True)  # Laredo, El Paso, etc.
    customs_broker = Column(String, nullable=True)
    customs_status = Column(String, nullable=True)

    notes = Column(Text)
    company_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    vehicle = relationship("Vehicle", back_populates="trips")
    driver = relationship("Driver", back_populates="trips")
    checkpoints = relationship("TripCheckpoint", back_populates="trip")
    fuel_stops = relationship("FuelStop", back_populates="trip")
    rest_stops = relationship("RestStop", back_populates="trip")


class TripCheckpoint(Base):
    __tablename__ = "trip_checkpoints"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    checkpoint_name = Column(String, nullable=False)
    checkpoint_type = Column(String)  # pickup, delivery, border, weigh_station, rest, fuel, customs
    lat = Column(Float)
    lng = Column(Float)
    country = Column(String)
    scheduled_time = Column(DateTime)
    actual_time = Column(DateTime, nullable=True)
    departure_time = Column(DateTime, nullable=True)
    dwell_time_minutes = Column(Integer, nullable=True)
    status = Column(String, default="pending")  # pending, arrived, completed, skipped
    notes = Column(Text)

    trip = relationship("Trip", back_populates="checkpoints")


class FuelStop(Base):
    __tablename__ = "fuel_stops"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    station_name = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    country = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    fuel_type = Column(String, default="diesel")
    liters = Column(Float)
    price_per_liter = Column(Float)
    total_cost = Column(Float)
    currency = Column(String, default="USD")  # USD, MXN, CAD
    odometer_reading = Column(Float)
    receipt_url = Column(String, nullable=True)

    trip = relationship("Trip", back_populates="fuel_stops")


class RestStop(Base):
    __tablename__ = "rest_stops"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=False)
    location_name = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    country = Column(String)
    rest_type = Column(String)  # short_break, long_break, sleeper_berth, off_duty
    start_time = Column(DateTime)
    end_time = Column(DateTime, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    food_expense = Column(Float, default=0)
    lodging_expense = Column(Float, default=0)
    other_expense = Column(Float, default=0)
    notes = Column(Text)

    trip = relationship("Trip", back_populates="rest_stops")


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    maintenance_type = Column(String)  # preventive, corrective, inspection, tire, brake, engine
    description = Column(Text)
    service_provider = Column(String)
    cost = Column(Float)
    currency = Column(String, default="USD")
    odometer_at_service = Column(Float)
    date_in = Column(DateTime)
    date_out = Column(DateTime, nullable=True)
    next_service_odometer = Column(Float, nullable=True)
    next_service_date = Column(DateTime, nullable=True)
    parts_replaced = Column(Text)  # JSON list
    invoice_number = Column(String)
    notes = Column(Text)

    vehicle = relationship("Vehicle", back_populates="maintenance_records")


class GPSPing(Base):
    __tablename__ = "gps_pings"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    trip_id = Column(Integer, ForeignKey("trips.id"), nullable=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    speed_kmh = Column(Float)
    heading = Column(Float)
    altitude = Column(Float)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    country = Column(String)
    event_type = Column(String, nullable=True)  # moving, stopped, idle, speeding, geofence_enter, geofence_exit

    vehicle = relationship("Vehicle", back_populates="gps_pings")
