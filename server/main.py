from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config.database import engine, Base
from app.api.routes import stores, products, routes, rfid
from app.config.settings import settings

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Gestión de Tiendas y Rutas",
    description="API para gestión de tiendas, productos, QR codes y planificación de rutas",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stores.router)
app.include_router(products.router)
app.include_router(routes.router)
app.include_router(rfid.router)


@app.get("/")
def root():
    return {
        "message": "Sistema de Gestión de Tiendas y Rutas API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
