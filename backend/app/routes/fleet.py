import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.fleet import (
    Vehicle,
    Driver,
    Trip,
    TripCheckpoint,
    FuelStop,
    RestStop,
    MaintenanceRecord,
    GPSPing,
)

router = APIRouter(prefix="/api/fleet", tags=["Fleet Management"])


# --- Schemas ---
class VehicleCreate(BaseModel):
    unit_number: str
    plate_number: str
    plate_country: str = "MX"
    vehicle_type: str
    make: str | None = None
    model: str | None = None
    year: int | None = None
    vin: str | None = None
    max_weight_kg: float | None = None
    max_volume_m3: float | None = None
    fuel_type: str = "diesel"
    fuel_capacity_liters: float | None = None
    us_dot_number: str | None = None
    mc_number: str | None = None
    hazmat_certified: bool = False
    oversize_permitted: bool = False


class VehicleUpdate(BaseModel):
    status: str | None = None
    current_lat: float | None = None
    current_lng: float | None = None
    current_location_name: str | None = None
    odometer_km: float | None = None
    plate_number: str | None = None


class DriverCreate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    email: str | None = None
    phone: str | None = None
    nationality: str = "MX"
    license_number: str
    license_country: str
    license_class: str | None = None
    hazmat_endorsement: bool = False
    daily_rate: float = 0
    per_diem_rate: float = 0
    home_base: str | None = None


class TripCreate(BaseModel):
    trip_number: str
    vehicle_id: int
    driver_id: int
    shipment_order_id: int | None = None
    origin_name: str
    origin_lat: float | None = None
    origin_lng: float | None = None
    origin_country: str = "MX"
    destination_name: str
    destination_lat: float | None = None
    destination_lng: float | None = None
    destination_country: str = "US"
    distance_km: float | None = None
    estimated_duration_hours: float | None = None
    scheduled_departure: str | None = None
    scheduled_arrival: str | None = None
    border_crossing_point: str | None = None
    revenue: float = 0


class TripUpdate(BaseModel):
    status: str | None = None
    actual_departure: str | None = None
    actual_arrival: str | None = None
    actual_border_crossing_time: str | None = None
    fuel_cost: float | None = None
    toll_cost: float | None = None
    food_allowance: float | None = None
    lodging_cost: float | None = None
    border_fees: float | None = None
    other_expenses: float | None = None
    customs_status: str | None = None
    notes: str | None = None


class FuelStopCreate(BaseModel):
    trip_id: int
    station_name: str | None = None
    lat: float | None = None
    lng: float | None = None
    country: str | None = None
    fuel_type: str = "diesel"
    liters: float
    price_per_liter: float
    total_cost: float
    currency: str = "USD"
    odometer_reading: float | None = None


class RestStopCreate(BaseModel):
    trip_id: int
    location_name: str | None = None
    lat: float | None = None
    lng: float | None = None
    country: str | None = None
    rest_type: str
    start_time: str
    end_time: str | None = None
    food_expense: float = 0
    lodging_expense: float = 0
    notes: str | None = None


class GPSPingCreate(BaseModel):
    vehicle_id: int
    trip_id: int | None = None
    lat: float
    lng: float
    speed_kmh: float | None = None
    heading: float | None = None
    event_type: str | None = None


class MaintenanceCreate(BaseModel):
    vehicle_id: int
    maintenance_type: str
    description: str | None = None
    service_provider: str | None = None
    cost: float = 0
    currency: str = "USD"
    odometer_at_service: float | None = None
    date_in: str | None = None


# --- Vehicles ---
@router.get("/vehicles")
def list_vehicles(
    status: str | None = None,
    vehicle_type: str | None = None,
    country: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(Vehicle).filter(Vehicle.is_active == True)
    if status:
        q = q.filter(Vehicle.status == status)
    if vehicle_type:
        q = q.filter(Vehicle.vehicle_type == vehicle_type)
    if country:
        q = q.filter(Vehicle.plate_country == country)
    return q.offset(skip).limit(limit).all()


@router.post("/vehicles")
def create_vehicle(data: VehicleCreate, db: Session = Depends(get_db)):
    vehicle = Vehicle(**data.model_dump())
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.get("/vehicles/{vehicle_id}")
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    v = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return v


@router.patch("/vehicles/{vehicle_id}")
def update_vehicle(vehicle_id: int, data: VehicleUpdate, db: Session = Depends(get_db)):
    v = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    for key, val in data.model_dump(exclude_none=True).items():
        setattr(v, key, val)
    db.commit()
    db.refresh(v)
    return v


# --- Drivers ---
@router.get("/drivers")
def list_drivers(
    status: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(Driver).filter(Driver.is_active == True)
    if status:
        q = q.filter(Driver.status == status)
    return q.offset(skip).limit(limit).all()


@router.post("/drivers")
def create_driver(data: DriverCreate, db: Session = Depends(get_db)):
    driver = Driver(**data.model_dump())
    db.add(driver)
    db.commit()
    db.refresh(driver)
    return driver


@router.get("/drivers/{driver_id}")
def get_driver(driver_id: int, db: Session = Depends(get_db)):
    d = db.query(Driver).filter(Driver.id == driver_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Driver not found")
    return d


# --- Trips ---
@router.get("/trips")
def list_trips(
    status: str | None = None,
    driver_id: int | None = None,
    vehicle_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    q = db.query(Trip)
    if status:
        q = q.filter(Trip.status == status)
    if driver_id:
        q = q.filter(Trip.driver_id == driver_id)
    if vehicle_id:
        q = q.filter(Trip.vehicle_id == vehicle_id)
    return q.order_by(Trip.created_at.desc()).offset(skip).limit(limit).all()


@router.post("/trips")
def create_trip(data: TripCreate, db: Session = Depends(get_db)):
    trip_data = data.model_dump()
    if trip_data.get("scheduled_departure"):
        trip_data["scheduled_departure"] = datetime.datetime.fromisoformat(trip_data["scheduled_departure"])
    if trip_data.get("scheduled_arrival"):
        trip_data["scheduled_arrival"] = datetime.datetime.fromisoformat(trip_data["scheduled_arrival"])
    trip = Trip(**trip_data)
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


@router.get("/trips/{trip_id}")
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    t = (
        db.query(Trip)
        .options(
            joinedload(Trip.vehicle),
            joinedload(Trip.driver),
            joinedload(Trip.checkpoints),
            joinedload(Trip.fuel_stops),
            joinedload(Trip.rest_stops),
        )
        .filter(Trip.id == trip_id)
        .first()
    )
    if not t:
        raise HTTPException(status_code=404, detail="Trip not found")
    return t


@router.patch("/trips/{trip_id}")
def update_trip(trip_id: int, data: TripUpdate, db: Session = Depends(get_db)):
    t = db.query(Trip).filter(Trip.id == trip_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Trip not found")
    updates = data.model_dump(exclude_none=True)
    for key in ["actual_departure", "actual_arrival", "actual_border_crossing_time"]:
        if key in updates and updates[key]:
            updates[key] = datetime.datetime.fromisoformat(updates[key])
    for key, val in updates.items():
        setattr(t, key, val)
    # Recalculate total cost
    t.total_cost = (
        (t.fuel_cost or 0)
        + (t.toll_cost or 0)
        + (t.food_allowance or 0)
        + (t.lodging_cost or 0)
        + (t.border_fees or 0)
        + (t.other_expenses or 0)
    )
    db.commit()
    db.refresh(t)
    return t


# --- Fuel Stops ---
@router.post("/fuel-stops")
def create_fuel_stop(data: FuelStopCreate, db: Session = Depends(get_db)):
    fs = FuelStop(**data.model_dump())
    db.add(fs)
    db.commit()
    db.refresh(fs)
    return fs


@router.get("/trips/{trip_id}/fuel-stops")
def get_trip_fuel_stops(trip_id: int, db: Session = Depends(get_db)):
    return db.query(FuelStop).filter(FuelStop.trip_id == trip_id).all()


# --- Rest Stops ---
@router.post("/rest-stops")
def create_rest_stop(data: RestStopCreate, db: Session = Depends(get_db)):
    rs_data = data.model_dump()
    rs_data["start_time"] = datetime.datetime.fromisoformat(rs_data["start_time"])
    if rs_data.get("end_time"):
        rs_data["end_time"] = datetime.datetime.fromisoformat(rs_data["end_time"])
        delta = rs_data["end_time"] - rs_data["start_time"]
        rs_data["duration_minutes"] = int(delta.total_seconds() / 60)
    rs = RestStop(**rs_data)
    db.add(rs)
    db.commit()
    db.refresh(rs)
    return rs


@router.get("/trips/{trip_id}/rest-stops")
def get_trip_rest_stops(trip_id: int, db: Session = Depends(get_db)):
    return db.query(RestStop).filter(RestStop.trip_id == trip_id).all()


# --- GPS ---
@router.post("/gps-pings")
def create_gps_ping(data: GPSPingCreate, db: Session = Depends(get_db)):
    ping = GPSPing(**data.model_dump())
    db.add(ping)
    # Also update vehicle position
    vehicle = db.query(Vehicle).filter(Vehicle.id == data.vehicle_id).first()
    if vehicle:
        vehicle.current_lat = data.lat
        vehicle.current_lng = data.lng
    db.commit()
    db.refresh(ping)
    return ping


@router.get("/vehicles/{vehicle_id}/tracking")
def get_vehicle_tracking(
    vehicle_id: int,
    hours: int = 24,
    db: Session = Depends(get_db),
):
    since = datetime.datetime.utcnow() - datetime.timedelta(hours=hours)
    pings = (
        db.query(GPSPing)
        .filter(GPSPing.vehicle_id == vehicle_id, GPSPing.timestamp >= since)
        .order_by(GPSPing.timestamp.desc())
        .all()
    )
    return pings


# --- Maintenance ---
@router.post("/maintenance")
def create_maintenance(data: MaintenanceCreate, db: Session = Depends(get_db)):
    m_data = data.model_dump()
    if m_data.get("date_in"):
        m_data["date_in"] = datetime.datetime.fromisoformat(m_data["date_in"])
    m = MaintenanceRecord(**m_data)
    db.add(m)
    # Set vehicle to maintenance
    v = db.query(Vehicle).filter(Vehicle.id == data.vehicle_id).first()
    if v:
        v.status = "maintenance"
        v.last_maintenance = datetime.datetime.utcnow()
    db.commit()
    db.refresh(m)
    return m


@router.get("/vehicles/{vehicle_id}/maintenance")
def get_vehicle_maintenance(vehicle_id: int, db: Session = Depends(get_db)):
    return (
        db.query(MaintenanceRecord)
        .filter(MaintenanceRecord.vehicle_id == vehicle_id)
        .order_by(MaintenanceRecord.date_in.desc())
        .all()
    )


# --- Dashboard Stats ---
@router.get("/dashboard/stats")
def fleet_dashboard_stats(db: Session = Depends(get_db)):
    total_vehicles = db.query(Vehicle).filter(Vehicle.is_active == True).count()
    in_transit = db.query(Vehicle).filter(Vehicle.status == "in_transit").count()
    available = db.query(Vehicle).filter(Vehicle.status == "available").count()
    maintenance = db.query(Vehicle).filter(Vehicle.status == "maintenance").count()
    at_border = db.query(Vehicle).filter(Vehicle.status == "at_border").count()

    total_drivers = db.query(Driver).filter(Driver.is_active == True).count()
    drivers_on_trip = db.query(Driver).filter(Driver.status == "on_trip").count()

    active_trips = db.query(Trip).filter(Trip.status.in_(["in_transit", "at_border", "dispatched"])).count()
    today = datetime.datetime.utcnow().date()
    today_start = datetime.datetime.combine(today, datetime.time.min)
    today_end = datetime.datetime.combine(today, datetime.time.max)
    deliveries_today = (
        db.query(Trip)
        .filter(Trip.status == "delivered", Trip.actual_arrival.between(today_start, today_end))
        .count()
    )

    return {
        "vehicles": {
            "total": total_vehicles,
            "in_transit": in_transit,
            "available": available,
            "maintenance": maintenance,
            "at_border": at_border,
        },
        "drivers": {
            "total": total_drivers,
            "on_trip": drivers_on_trip,
            "available": total_drivers - drivers_on_trip,
        },
        "trips": {
            "active": active_trips,
            "deliveries_today": deliveries_today,
        },
    }
