"""Database models and initialization using SQLAlchemy."""

from datetime import datetime
from typing import List
import json

from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import Session

from config import DATABASE_URL

# Create async engine
engine = create_async_engine(DATABASE_URL, echo=False)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()


class Incident(Base):
    """Incident/Alert table - records bypass detection events."""
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    sensor_ids = Column(Text, nullable=False)  # JSON array as string
    confidence_score = Column(Float, nullable=False)
    alert_type = Column(String(20), nullable=False)  # critical, warning, info
    line_stopped = Column(Boolean, default=False, nullable=False)
    acknowledged = Column(Boolean, default=False, nullable=False)
    acknowledged_by = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)

    def get_sensor_ids(self) -> List[str]:
        """Parse sensor_ids from JSON string."""
        return json.loads(self.sensor_ids) if self.sensor_ids else []

    def set_sensor_ids(self, sensor_list: List[str]):
        """Store sensor_ids as JSON string."""
        self.sensor_ids = json.dumps(sensor_list)

    def to_dict(self):
        """Convert to dictionary for API response."""
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "sensor_ids": self.get_sensor_ids(),
            "confidence_score": self.confidence_score,
            "alert_type": self.alert_type,
            "line_stopped": self.line_stopped,
            "acknowledged": self.acknowledged,
            "acknowledged_by": self.acknowledged_by,
            "notes": self.notes
        }


class SensorReading(Base):
    """Sensor readings table - historical sensor data for analysis."""
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    sensor_id = Column(String(50), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    status = Column(Integer, nullable=False)  # 0=off, 1=active
    encrypted = Column(Boolean, default=False, nullable=False)
    location = Column(String(100), nullable=True)

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "sensor_id": self.sensor_id,
            "timestamp": self.timestamp,
            "status": self.status,
            "encrypted": self.encrypted,
            "location": self.location
        }


async def init_db():
    """Initialize the database (create tables)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("[DATABASE] Tables created successfully")


async def get_db() -> AsyncSession:
    """Get database session (dependency injection)."""
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


# CRUD operations

async def create_incident(
    session: AsyncSession,
    sensor_ids: List[str],
    confidence_score: float,
    alert_type: str,
    line_stopped: bool = False
) -> Incident:
    """Create a new incident record."""
    incident = Incident(
        sensor_ids=json.dumps(sensor_ids),
        confidence_score=confidence_score,
        alert_type=alert_type,
        line_stopped=line_stopped,
        acknowledged=False
    )
    session.add(incident)
    await session.commit()
    await session.refresh(incident)
    print(f"[DATABASE] Created incident #{incident.id}: {alert_type} - {sensor_ids}")
    return incident


async def get_recent_incidents(session: AsyncSession, limit: int = 50) -> List[Incident]:
    """Get recent incidents ordered by timestamp."""
    from sqlalchemy import select, desc

    stmt = select(Incident).order_by(desc(Incident.timestamp)).limit(limit)
    result = await session.execute(stmt)
    incidents = result.scalars().all()
    return list(incidents)


async def get_unacknowledged_incidents(session: AsyncSession) -> List[Incident]:
    """Get all unacknowledged incidents."""
    from sqlalchemy import select

    stmt = select(Incident).where(Incident.acknowledged == False).order_by(Incident.timestamp.desc())
    result = await session.execute(stmt)
    incidents = result.scalars().all()
    return list(incidents)


async def acknowledge_incident(
    session: AsyncSession,
    incident_id: int,
    acknowledged_by: str,
    notes: str = None
) -> Incident:
    """Acknowledge an incident."""
    from sqlalchemy import select

    stmt = select(Incident).where(Incident.id == incident_id)
    result = await session.execute(stmt)
    incident = result.scalar_one_or_none()

    if incident:
        incident.acknowledged = True
        incident.acknowledged_by = acknowledged_by
        if notes:
            incident.notes = notes
        await session.commit()
        await session.refresh(incident)
        print(f"[DATABASE] Incident #{incident_id} acknowledged by {acknowledged_by}")

    return incident


async def save_sensor_reading(
    session: AsyncSession,
    sensor_id: str,
    status: int,
    location: str,
    encrypted: bool = False
) -> SensorReading:
    """Save a sensor reading to the database."""
    reading = SensorReading(
        sensor_id=sensor_id,
        status=status,
        location=location,
        encrypted=encrypted
    )
    session.add(reading)
    await session.commit()
    return reading


async def get_sensor_history(
    session: AsyncSession,
    sensor_id: str,
    limit: int = 100
) -> List[SensorReading]:
    """Get historical readings for a specific sensor."""
    from sqlalchemy import select, desc

    stmt = (
        select(SensorReading)
        .where(SensorReading.sensor_id == sensor_id)
        .order_by(desc(SensorReading.timestamp))
        .limit(limit)
    )
    result = await session.execute(stmt)
    readings = result.scalars().all()
    return list(readings)


if __name__ == "__main__":
    # Test database initialization
    import asyncio

    async def test_db():
        print("Initializing database...")
        await init_db()

        # Test creating an incident
        async with async_session_maker() as session:
            incident = await create_incident(
                session,
                sensor_ids=["SENSOR_01", "SENSOR_03"],
                confidence_score=0.92,
                alert_type="critical",
                line_stopped=True
            )
            print(f"Created incident: {incident.to_dict()}")

            # Get recent incidents
            incidents = await get_recent_incidents(session, limit=10)
            print(f"\nRecent incidents: {len(incidents)}")
            for inc in incidents:
                print(f"  - #{inc.id}: {inc.alert_type} @ {inc.timestamp}")

    asyncio.run(test_db())
