"""FastAPI application - Bypass Detection System backend."""

import asyncio
from datetime import datetime
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession

# Local imports
from config import CORS_ORIGINS, SIMULATION_INTERVAL
from models import (
    SystemStatus, SensorReading, BypassDetection, IncidentResponse,
    TriggerBypassRequest, AcknowledgeIncidentRequest, IncidentCreate
)
from database import (
    init_db, get_db, create_incident, get_recent_incidents,
    acknowledge_incident as db_acknowledge_incident
)
from sensor_simulator import simulator
from bypass_detector import detector
from alert_system import alert_system


# Background task management
background_task = None
running = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown."""
    # Startup
    print("\n" + "="*60)
    print("  SAFETY SENSOR BYPASS DETECTION SYSTEM")
    print("  Starting up...")
    print("="*60 + "\n")

    # Initialize database
    await init_db()

    # Start background monitoring
    global background_task, running
    running = True
    background_task = asyncio.create_task(monitoring_loop())

    print("\n[OK] System ready")
    print("[OK] Monitoring started")
    print("[OK] API server running\n")

    yield

    # Shutdown
    print("\n[SYSTEM] Shutting down...")
    running = False
    if background_task:
        background_task.cancel()
        try:
            await background_task
        except asyncio.CancelledError:
            pass
    print("[SYSTEM] Goodbye!\n")


# Create FastAPI app
app = FastAPI(
    title="Bypass Detection System API",
    description="Real-time safety sensor bypass detection with FHE and ML",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# State management
current_sensor_readings = []
last_detection_result = None


async def monitoring_loop():
    """Background task: continuous sensor monitoring and bypass detection."""
    global current_sensor_readings, last_detection_result

    print("[MONITOR] Starting continuous monitoring loop...")

    while running:
        try:
            # Get current sensor readings
            readings = simulator.get_sensor_readings()
            current_sensor_readings = readings

            # Detect bypass (with FHE)
            detection_result = detector.detect_bypass(readings, use_fhe=True)
            last_detection_result = detection_result

            # If bypass detected, create alert
            if detection_result['bypass_detected']:
                # Create alert
                alert = alert_system.create_alert(
                    alert_type=detection_result['alert_type'],
                    message=detection_result['message'],
                    confidence_score=detection_result['confidence_score'],
                    affected_sensors=detection_result['affected_sensors']
                )

                # Broadcast alert to WebSocket clients
                await alert_system.broadcast_alert(alert)

                # Stop simulator line if critical
                if detection_result['alert_type'] == "critical":
                    simulator.stop_line()

                # Save to database
                async with async_session_maker() as session:
                    await create_incident(
                        session,
                        sensor_ids=detection_result['affected_sensors'],
                        confidence_score=detection_result['confidence_score'],
                        alert_type=detection_result['alert_type'],
                        line_stopped=(detection_result['alert_type'] == "critical")
                    )

            # Broadcast status update to WebSocket clients
            status = get_current_status()
            await alert_system.broadcast_status(status)

            # Wait before next reading
            await asyncio.sleep(SIMULATION_INTERVAL)

        except Exception as e:
            print(f"[MONITOR] Error in monitoring loop: {e}")
            await asyncio.sleep(SIMULATION_INTERVAL)


def get_current_status() -> dict:
    """Get current system status."""
    alert_status = alert_system.get_system_status()

    num_active = sum(1 for r in current_sensor_readings if r['status'] == 1)
    total_sensors = len(current_sensor_readings)

    # Determine overall status
    if alert_system.has_critical_alerts():
        status = "alert"
    elif not alert_system.line_running:
        status = "stopped"
    else:
        status = "running"

    return {
        'status': status,
        'active_sensors': num_active,
        'total_sensors': total_sensors,
        'line_running': alert_system.line_running and simulator.production_active,
        'active_alerts': alert_status['active_alerts'],
        'last_update': datetime.now().isoformat()
    }


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Bypass Detection System API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/api/status", response_model=SystemStatus)
async def get_status():
    """Get current system status."""
    return get_current_status()


@app.get("/api/sensors", response_model=List[SensorReading])
async def get_sensors():
    """Get current sensor readings."""
    return current_sensor_readings


@app.get("/api/detection")
async def get_detection():
    """Get last detection result."""
    if last_detection_result:
        return last_detection_result
    return {"message": "No detection results yet"}


@app.get("/api/incidents", response_model=List[IncidentResponse])
async def get_incidents(
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Get recent incidents from database."""
    incidents = await get_recent_incidents(db, limit=limit)
    return [incident.to_dict() for incident in incidents]


@app.post("/api/trigger-bypass")
async def trigger_bypass(request: TriggerBypassRequest):
    """Manually trigger a bypass for demo purposes."""
    simulator.trigger_manual_bypass(request.sensor_id, duration=request.duration)

    return {
        "message": f"Bypass triggered for {request.sensor_id}",
        "duration": request.duration,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/acknowledge/{incident_id}")
async def acknowledge_incident_endpoint(
    incident_id: int,
    request: AcknowledgeIncidentRequest,
    db: AsyncSession = Depends(get_db)
):
    """Acknowledge an incident."""
    # Acknowledge in database
    incident = await db_acknowledge_incident(
        db,
        incident_id=incident_id,
        acknowledged_by=request.acknowledged_by,
        notes=request.notes
    )

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    # Also acknowledge in alert system
    alert_system.acknowledge_alert(incident_id, request.acknowledged_by)

    return {
        "message": "Incident acknowledged",
        "incident": incident.to_dict()
    }


@app.post("/api/reset")
async def reset_system():
    """Reset the system (clear alerts, restart line)."""
    simulator.reset()
    alert_system.clear_all_alerts()

    return {
        "message": "System reset successfully",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/alerts")
async def get_alerts():
    """Get active and recent alerts."""
    return {
        "active": alert_system.get_active_alerts(),
        "recent": alert_system.get_recent_alerts(limit=20)
    }


# WebSocket endpoint

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates.

    Messages sent:
    - type: "status" - System status updates
    - type: "sensors" - Sensor readings
    - type: "alert" - New alert
    - type: "detection" - Detection result
    """
    await websocket.accept()
    alert_system.subscribe(websocket)

    try:
        # Send initial data
        await websocket.send_json({
            'type': 'status',
            'data': get_current_status()
        })

        await websocket.send_json({
            'type': 'sensors',
            'data': current_sensor_readings
        })

        # Keep connection alive and handle incoming messages
        while True:
            # Wait for messages from client
            message = await websocket.receive_json()

            # Handle client requests
            if message.get('type') == 'get_status':
                await websocket.send_json({
                    'type': 'status',
                    'data': get_current_status()
                })
            elif message.get('type') == 'get_sensors':
                await websocket.send_json({
                    'type': 'sensors',
                    'data': current_sensor_readings
                })

    except WebSocketDisconnect:
        print("[WS] Client disconnected")
    except Exception as e:
        print(f"[WS] Error: {e}")
    finally:
        alert_system.unsubscribe(websocket)


# Import async_session_maker here to avoid circular imports
from database import async_session_maker


if __name__ == "__main__":
    import uvicorn

    print("\n" + "="*60)
    print("  Starting Bypass Detection System Server")
    print("="*60 + "\n")

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Set to True for development
        log_level="info"
    )
