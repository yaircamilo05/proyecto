from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.config.database import Base


class Store(Base):
    __tablename__ = "stores"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    direccion = Column(String, nullable=False)
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    
    # Relationship
    productos = relationship("Product", back_populates="tienda", cascade="all, delete-orphan")
    

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    descripcion = Column(Text)
    precio = Column(Float, nullable=False)
    id_tienda = Column(Integer, ForeignKey("stores.id"), nullable=False)
    qr_code = Column(Text)  # Base64 encoded QR code
    
    # Relationship
    tienda = relationship("Store", back_populates="productos")


class Route(Base):
    __tablename__ = "routes"
    
    id = Column(Integer, primary_key=True, index=True)
    fecha_planeada = Column(DateTime, nullable=False)
    tiendas_ids = Column(JSON, nullable=False)  # List of store IDs
    orden_optimo = Column(JSON, nullable=False)  # Optimal order of visit
    distancia_total = Column(Float, nullable=False)  # in meters
    duracion_total = Column(Float, nullable=False)  # in seconds
    geometry = Column(JSON, nullable=True)  # GeoJSON geometry
    stores_positions = Column(JSON, nullable=True)  # Store locations with details
    created_at = Column(DateTime, default=datetime.utcnow)
