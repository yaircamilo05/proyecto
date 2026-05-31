from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.dependencies import get_db
from app.models.models import Route
from app.schemas.schemas import (
    RouteResponse, 
    OptimalRouteRequest, 
    OptimalRouteResponse,
    StorePosition
)
from app.services.route_service import plan_optimal_route

router = APIRouter(prefix="/routes", tags=["routes"])


@router.post("/optimal", response_model=OptimalRouteResponse)
async def create_optimal_route(
    request: OptimalRouteRequest, 
    db: Session = Depends(get_db)
):
    """
    Create an optimal route for the given stores.
    
    - Receives list of store IDs and planned date
    - Calls OpenRouteService for optimization
    - Saves route to database
    - Returns optimal order with distance and duration
    """
    try:
        route = await plan_optimal_route(db, request)
        
        return OptimalRouteResponse(
            route_id=route.id,
            fecha_planeada=route.fecha_planeada,
            tiendas_ids=route.tiendas_ids,
            orden_optimo=route.orden_optimo,
            distancia_total=route.distancia_total,
            duracion_total=route.duracion_total,
            distancia_km=round(route.distancia_total / 1000, 2),
            duracion_minutos=round(route.duracion_total / 60, 2),
            geometry=route.geometry or {},
            stores_positions=[StorePosition(**pos) for pos in (route.stores_positions or [])]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error planning route: {str(e)}"
        )


@router.get("/", response_model=List[RouteResponse])
def list_routes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all planned routes"""
    routes = db.query(Route).offset(skip).limit(limit).all()
    return routes


@router.get("/{route_id}", response_model=RouteResponse)
def get_route(route_id: int, db: Session = Depends(get_db)):
    """Get a specific route by ID"""
    route = db.query(Route).filter(Route.id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route


@router.delete("/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_route(route_id: int, db: Session = Depends(get_db)):
    """Delete a route"""
    db_route = db.query(Route).filter(Route.id == route_id).first()
    if not db_route:
        raise HTTPException(status_code=404, detail="Route not found")
    
    db.delete(db_route)
    db.commit()
    return None
