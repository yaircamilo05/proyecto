from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.core.dependencies import get_db
from app.models.models import Route, Product, Store
from app.services.websocket_manager import ws_manager
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/rfid", tags=["RFID"])


class RFIDReadRequest(BaseModel):
    """Request model for RFID card read"""
    rfid_data: str  # RFID card UID or data
    product_id: Optional[int] = None  # Optional product ID if RFID is linked to product
    route_id: Optional[int] = None  # Optional route ID to display


@router.post("/read")
async def rfid_read(
    request: RFIDReadRequest,
    db: Session = Depends(get_db)
):
    """
    Endpoint called by Arduino when RFID card is read.
    Broadcasts route information to all connected WebSocket clients.
    
    Args:
        request: RFID data and optional product/route ID
        db: Database session
        
    Returns:
        Confirmation and route data
    """
    logger.info(f"RFID card read: {request.rfid_data}")
    
    route_data = None
    
    # If route_id provided, fetch that specific route
    if request.route_id:
        route = db.query(Route).filter(Route.id == request.route_id).first()
        if not route:
            raise HTTPException(status_code=404, detail="Route not found")
        
        route_data = {
            "id": route.id,
            "geometry": route.geometry,
            "stores_positions": route.stores_positions,
            "distancia_total": route.distancia_total,
            "duracion_total": route.duracion_total,
            "orden_optimo": route.orden_optimo,
            "timestamp": datetime.now().isoformat()
        }
    
    # If product_id provided, find a route that includes that product's store
    elif request.product_id:
        product = db.query(Product).filter(Product.id == request.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Find the most recent route that includes this product's store
        route = db.query(Route).filter(
            Route.tiendas_ids.contains([product.tienda_id])
        ).order_by(Route.created_at.desc()).first()
        
        if route:
            route_data = {
                "id": route.id,
                "geometry": route.geometry,
                "stores_positions": route.stores_positions,
                "distancia_total": route.distancia_total,
                "duracion_total": route.duracion_total,
                "orden_optimo": route.orden_optimo,
                "product_id": product.id,
                "product_name": product.nombre,
                "store_name": product.store.nombre,
                "timestamp": datetime.now().isoformat()
            }
    
    # If no route found, get the most recent route
    if not route_data:
        route = db.query(Route).order_by(Route.created_at.desc()).first()
        if route:
            route_data = {
                "id": route.id,
                "geometry": route.geometry,
                "stores_positions": route.stores_positions,
                "distancia_total": route.distancia_total,
                "duracion_total": route.duracion_total,
                "orden_optimo": route.orden_optimo,
                "timestamp": datetime.now().isoformat()
            }
    
    # Broadcast to all WebSocket clients
    if route_data:
        message = {
            "type": "route_update",
            "rfid_data": request.rfid_data,
            "timestamp": route_data.get("timestamp"),
            "route": route_data
        }
        await ws_manager.broadcast(message)
        logger.info(f"📡 Ruta broadcasted a {len(ws_manager.active_connections)} clientes")
    
    return {
        "status": "success",
        "rfid_data": request.rfid_data,
        "message": "RFID read successfully",
        "route_broadcasted": route_data is not None,
        "route_data": route_data
    }


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for Vue app to receive real-time route updates.
    
    Usage in Vue:
        const ws = new WebSocket('ws://localhost:3000/rfid/ws');
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            // Update map with data.route
        };
    """
    await ws_manager.connect(websocket)
    
    try:
        while True:
            # Keep connection alive and wait for messages
            data = await websocket.receive_text()
            
            # Optional: Handle ping/pong or client messages
            if data == "ping":
                await websocket.send_text("pong")
    
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket)
