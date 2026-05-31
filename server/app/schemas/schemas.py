from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# Store Schemas
class StoreBase(BaseModel):
    nombre: str
    direccion: str
    latitud: float = Field(..., ge=-90, le=90)
    longitud: float = Field(..., ge=-180, le=180)


class StoreCreate(StoreBase):
    pass


class StoreUpdate(BaseModel):
    nombre: Optional[str] = None
    direccion: Optional[str] = None
    latitud: Optional[float] = Field(None, ge=-90, le=90)
    longitud: Optional[float] = Field(None, ge=-180, le=180)


class StoreResponse(StoreBase):
    id: int
    
    class Config:
        from_attributes = True


# Product Schemas
class ProductBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    precio: float = Field(..., gt=0)
    id_tienda: int


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    precio: Optional[float] = Field(None, gt=0)
    id_tienda: Optional[int] = None


class ProductResponse(ProductBase):
    id: int
    qr_code: Optional[str] = None
    
    class Config:
        from_attributes = True


# Route Schemas
class RouteBase(BaseModel):
    fecha_planeada: datetime
    tiendas_ids: List[int]


class RouteCreate(RouteBase):
    orden_optimo: List[int]
    distancia_total: float
    duracion_total: float


class RouteResponse(RouteBase):
    id: int
    orden_optimo: List[int]
    distancia_total: float
    duracion_total: float
    geometry: Optional[dict] = None
    stores_positions: Optional[List[dict]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Optimal Route Request/Response
class StartLocation(BaseModel):
    latitud: float = Field(..., ge=-90, le=90)
    longitud: float = Field(..., ge=-180, le=180)


class OptimalRouteRequest(BaseModel):
    tienda_ids: List[int] = Field(..., min_length=2)
    fecha_planeada: datetime
    start_location: Optional[StartLocation] = None  # Current position


class StorePosition(BaseModel):
    id: int
    nombre: str
    latitud: float
    longitud: float
    orden: int  # Order in the optimized route


class OptimalRouteResponse(BaseModel):
    route_id: int
    fecha_planeada: datetime
    tiendas_ids: List[int]
    orden_optimo: List[int]
    distancia_total: float  # meters
    duracion_total: float  # seconds
    distancia_km: float
    duracion_minutos: float
    geometry: dict  # GeoJSON geometry for drawing the route
    stores_positions: List[StorePosition]  # Store details with positions