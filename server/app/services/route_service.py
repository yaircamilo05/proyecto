from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.models.models import Route, Store
from app.services.ors_service import ors_client
from app.services.geolocation_service import geolocation_service
from app.schemas.schemas import OptimalRouteRequest


async def plan_optimal_route(
    db: Session, 
    request: OptimalRouteRequest
) -> Route:
    """
    Plan an optimal route for the given stores.
    
    Args:
        db: Database session
        request: OptimalRouteRequest with store IDs and planned date
        
    Returns:
        Created Route object
    """
    # Fetch stores from database
    stores = db.query(Store).filter(Store.id.in_(request.tienda_ids)).all()
    
    if len(stores) != len(request.tienda_ids):
        raise ValueError("One or more store IDs not found")
    
    # Create coordinate mapping
    store_coords = {
        store.id: (store.longitud, store.latitud) 
        for store in stores
    }
    
    # Build coordinates list in the order of request
    coordinates = [store_coords[store_id] for store_id in request.tienda_ids]
    
    # Get start coordinates: use provided location, or get real server location
    start_coords = None
    if request.start_location:
        start_coords = (request.start_location.longitud, request.start_location.latitud)
    else:
        # Get real server location dynamically based on IP
        start_coords = await geolocation_service.get_server_location_coords()
    
    # Call OpenRouteService to optimize
    route_data = await ors_client.optimize_route(coordinates, start_coords)
    
    # Map optimized order back to store IDs
    orden_optimo = [request.tienda_ids[idx] for idx in route_data["orden_optimo"]]
    
    # Build stores positions list with order
    stores_positions = []
    for order_idx, store_id in enumerate(orden_optimo):
        store = next(s for s in stores if s.id == store_id)
        stores_positions.append({
            "id": store.id,
            "nombre": store.nombre,
            "latitud": store.latitud,
            "longitud": store.longitud,
            "orden": order_idx + 1
        })
    
    # Create and save route
    route = Route(
        fecha_planeada=request.fecha_planeada,
        tiendas_ids=request.tienda_ids,
        orden_optimo=orden_optimo,
        distancia_total=route_data["distancia_total"],
        duracion_total=route_data["duracion_total"],
        geometry=route_data.get("geometry", {}),
        stores_positions=stores_positions
    )
    
    db.add(route)
    db.commit()
    db.refresh(route)
    
    return route
