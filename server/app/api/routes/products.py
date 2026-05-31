from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.dependencies import get_db
from app.models.models import Product, Store
from app.schemas.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.services.qr_service import generate_qr_code

router = APIRouter(prefix="/products", tags=["products"])


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """Create a new product with QR code"""
    # Verify store exists
    store = db.query(Store).filter(Store.id == product.id_tienda).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")
    
    # Create product
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.flush()  # Get ID without committing
    
    # Generate QR code with product info
    qr_data = f"product_id:{db_product.id}"
    db_product.qr_code = generate_qr_code(qr_data)
    
    db.commit()
    db.refresh(db_product)
    return db_product


@router.get("/", response_model=List[ProductResponse])
def list_products(
    skip: int = 0, 
    limit: int = 100, 
    id_tienda: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List all products, optionally filtered by store"""
    query = db.query(Product)
    if id_tienda:
        query = query.filter(Product.id_tienda == id_tienda)
    products = query.offset(skip).limit(limit).all()
    return products


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a specific product by ID"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/qr/{qr_data}", response_model=ProductResponse)
def get_product_by_qr(qr_data: str, db: Session = Depends(get_db)):
    """Get product information from QR data (format: product_id:123)"""
    try:
        # Parse QR data
        if not qr_data.startswith("product_id:"):
            raise ValueError("Invalid QR format")
        
        product_id = int(qr_data.split(":")[1])
        product = db.query(Product).filter(Product.id == product_id).first()
        
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        return product
    except (ValueError, IndexError):
        raise HTTPException(status_code=400, detail="Invalid QR code format")


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int, 
    product_update: ProductUpdate, 
    db: Session = Depends(get_db)
):
    """Update a product"""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_update.model_dump(exclude_unset=True)
    
    # Verify new store exists if being updated
    if "id_tienda" in update_data:
        store = db.query(Store).filter(Store.id == update_data["id_tienda"]).first()
        if not store:
            raise HTTPException(status_code=404, detail="Store not found")
    
    for key, value in update_data.items():
        setattr(db_product, key, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product"""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(db_product)
    db.commit()
    return None
