# Sistema de Gestión de Tiendas y Rutas Óptimas

API REST construida con FastAPI para la gestión integral de tiendas, productos con códigos QR y planificación automática de rutas óptimas de entrega en Manizales, Colombia.

## 🎯 Objetivo del Proyecto

Este sistema resuelve el problema de optimización de rutas de entrega para negocios que necesitan visitar múltiples tiendas o puntos de venta. Utilizando algoritmos de optimización de OpenRouteService, calcula automáticamente la ruta más eficiente, reduciendo tiempo y costos de desplazamiento.

### Casos de Uso

- **Distribuidores**: Planificar rutas diarias de entrega a múltiples puntos de venta
- **Vendedores**: Organizar visitas comerciales minimizando distancias
- **Logística**: Optimizar rutas de reparto en zonas urbanas
- **Inventario**: Gestión de productos con códigos QR para trazabilidad

## ✨ Características Principales

### 1. Gestión de Tiendas
- CRUD completo de tiendas con ubicaciones geográficas reales
- Almacenamiento de coordenadas (latitud/longitud)
- Direcciones físicas en Manizales, Colombia

### 2. Gestión de Productos
- CRUD de productos asociados a tiendas
- **Generación automática de códigos QR** (Base64) por producto
- Consulta de información de producto mediante escaneo de QR
- Precios y descripciones

### 3. Planificación de Rutas Óptimas
- **Optimización automática** del orden de visitas usando OpenRouteService
- Cálculo de distancia total y duración estimada
- **Geometría completa de la ruta** (GeoJSON) para visualización en mapas
- **Posiciones de tiendas** con orden de visita numerado
- Organización de entregas por fecha

### 4. Visualización de Rutas
- Datos listos para integración con Leaflet, Google Maps o Mapbox
- LineString GeoJSON con todas las calles de la ruta
- Coordenadas exactas de cada tienda con orden de visita
- Información de distancia en km y duración en minutos

## 🏗️ Arquitectura

```
server/
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── stores.py      # Endpoints de tiendas
│   │       ├── products.py    # Endpoints de productos
│   │       └── routes.py      # Endpoints de rutas
│   ├── config/
│   │   ├── settings.py        # Configuración con pydantic-settings
│   │   └── database.py        # Conexión a PostgreSQL
│   ├── core/
│   │   └── dependencies.py    # Dependencias compartidas
│   ├── models/
│   │   └── models.py          # Modelos SQLAlchemy
│   ├── schemas/
│   │   └── schemas.py         # Schemas Pydantic
│   └── services/
│       ├── qr_service.py      # Generación de QR codes
│       ├── ors_service.py     # Cliente OpenRouteService
│       └── route_service.py   # Lógica de rutas
├── main.py                    # Punto de entrada
├── requirements.txt           # Dependencias
├── seed.sql                   # Datos iniciales
└── .env                       # Variables de entorno
```

## Instalación

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Configurar variables de entorno

El archivo `.env` ya existe con:

```env
PORT=3000
DB_USER=postgres
DB_HOST=localhost
DB_NAME=postgres
DB_PASSWORD=ETXnta82
DB_PORT=5432
ORS_API_KEY=eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjgyYzkyMTZiNTVkNjQ0ZDA4OGM0YjBjMDNhOTU3MzI3IiwiaCI6Im11cm11cjY0In0=
```

### 3. Inicializar base de datos

```bash
# Ejecutar el script SQL
psql -U postgres -d postgres -f seed.sql
```

### 4. Ejecutar la aplicación

```bash
python main.py
```

O con uvicorn:

```bash
uvicorn main:app --reload --port 3000
```

La API estará disponible en: `http://localhost:3000`

Documentación interactiva: `http://localhost:3000/docs`

## Endpoints

### Tiendas

#### Crear tienda
```http
POST /stores/
Content-Type: application/json

{
  "nombre": "Tienda Versalles",
  "direccion": "Calle 30 #20-10, Versalles, Manizales",
  "latitud": 5.0612,
  "longitud": -75.5021
}
```

**Respuesta:**
```json
{
  "id": 6,
  "nombre": "Tienda Versalles",
  "direccion": "Calle 30 #20-10, Versalles, Manizales",
  "latitud": 5.0612,
  "longitud": -75.5021
}
```

#### Listar tiendas
```http
GET /stores/
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "nombre": "Tienda Centro",
    "direccion": "Calle 22 #23-45, Centro, Manizales",
    "latitud": 5.0689,
    "longitud": -75.5174
  },
  {
    "id": 2,
    "nombre": "Tienda Milán",
    "direccion": "Carrera 23 #65-78, Milán, Manizales",
    "latitud": 5.0528,
    "longitud": -75.4897
  }
]
```

#### Obtener tienda por ID
```http
GET /stores/1
```

#### Actualizar tienda
```http
PUT /stores/1
Content-Type: application/json

{
  "nombre": "Tienda Centro Actualizada"
}
```

#### Eliminar tienda
```http
DELETE /stores/1
```

### Productos

#### Crear producto
```http
POST /products/
Content-Type: application/json

{
  "nombre": "Café Especial 1kg",
  "descripcion": "Café de origen único",
  "precio": 45000,
  "id_tienda": 1
}
```

**Respuesta:**
```json
{
  "id": 11,
  "nombre": "Café Especial 1kg",
  "descripcion": "Café de origen único",
  "precio": 45000,
  "id_tienda": 1,
  "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..."
}
```

#### Listar productos
```http
GET /products/
```

#### Listar productos por tienda
```http
GET /products/?id_tienda=1
```

#### Obtener producto por ID
```http
GET /products/1
```

#### Obtener producto por QR
```http
GET /products/qr/product_id:11
```

**Respuesta:**
```json
{
  "id": 11,
  "nombre": "Café Especial 1kg",
  "descripcion": "Café de origen único",
  "precio": 45000,
  "id_tienda": 1,
  "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..."
}
```

#### Actualizar producto
```http
PUT /products/1
Content-Type: application/json

{
  "precio": 27000
}
```

#### Eliminar producto
```http
DELETE /products/1
```

### Rutas

#### Crear ruta óptima
```http
POST /routes/optimal
Content-Type: application/json

{
  "tienda_ids": [1, 2, 3, 4, 5],
  "fecha_planeada": "2025-11-25T08:00:00"
}
```

**Respuesta:**
```json
{
  "route_id": 2,
  "fecha_planeada": "2025-11-25T08:00:00",
  "tiendas_ids": [1, 2, 3, 4, 5],
  "orden_optimo": [1, 3, 4, 2, 5],
  "distancia_total": 11234.5,
  "duracion_total": 1456.0,
  "distancia_km": 11.23,
  "duracion_minutos": 24.27
}
```

#### Listar rutas
```http
GET /routes/
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "fecha_planeada": "2025-11-25T08:00:00",
    "tiendas_ids": [1, 2, 3, 4, 5],
    "orden_optimo": [1, 2, 3, 4, 5],
    "distancia_total": 12500.0,
    "duracion_total": 1800.0,
    "created_at": "2025-11-21T10:30:00"
  }
]
```

#### Obtener ruta por ID
```http
GET /routes/1
```

#### Eliminar ruta
```http
DELETE /routes/1
```

## Modelos de Datos

### Store (Tienda)
- `id`: Integer (PK)
- `nombre`: String
- `direccion`: String
- `latitud`: Float (-90 a 90)
- `longitud`: Float (-180 a 180)

### Product (Producto)
- `id`: Integer (PK)
- `nombre`: String
- `descripcion`: Text
- `precio`: Float (> 0)
- `id_tienda`: Integer (FK → stores.id)
- `qr_code`: Text (Base64)

### Route (Ruta)
- `id`: Integer (PK)
- `fecha_planeada`: DateTime
- `tiendas_ids`: JSON (lista de IDs)
- `orden_optimo`: JSON (orden de visita)
- `distancia_total`: Float (metros)
- `duracion_total`: Float (segundos)
- `created_at`: DateTime

## Servicios

### QR Service
Genera códigos QR en formato Base64 con el patrón `product_id:{id}`.

### OpenRouteService Client
Integración con la API de OpenRouteService para:
- Optimización de rutas con múltiples puntos
- Cálculo de distancias y duraciones
- Determinación del orden óptimo de visita

### Route Service
Orquesta la planificación de rutas:
1. Valida existencia de tiendas
2. Extrae coordenadas
3. Llama a OpenRouteService
4. Guarda ruta en BD

## Tecnologías

- **FastAPI**: Framework web moderno y rápido
- **SQLAlchemy**: ORM para PostgreSQL
- **Pydantic**: Validación de datos
- **httpx**: Cliente HTTP async para OpenRouteService
- **qrcode**: Generación de códigos QR
- **PostgreSQL**: Base de datos relacional

## Datos Iniciales (seed.sql)

El archivo `seed.sql` incluye:

**5 Tiendas en Manizales:**
1. Tienda Centro (Centro)
2. Tienda Milán (Milán)
3. Tienda Cable Plaza (Cable Plaza)
4. Tienda Chipre (Chipre)
5. Tienda Palermo (Palermo)

**10 Productos:**
- 2 productos por tienda
- Precios entre $3,500 y $45,000 COP
- Productos típicos de la región (café, panela, queso, etc.)

**1 Ruta de Ejemplo:**
- Visita las 5 tiendas
- Fecha planeada: 2025-11-25
- Datos estimados de distancia y duración

## Comandos Útiles

### Crear base de datos desde cero
```bash
psql -U postgres -c "CREATE DATABASE manizales_routes;"
psql -U postgres -d manizales_routes -f seed.sql
```

### Ejecutar con hot reload
```bash
uvicorn main:app --reload --port 3000
```

### Ver logs de la aplicación
La aplicación crea las tablas automáticamente al iniciar usando SQLAlchemy.

## Notas Importantes

- Los códigos QR se generan automáticamente al crear un producto
- El formato del QR es: `product_id:{id}`
- Las coordenadas en `seed.sql` son ubicaciones reales en Manizales
- OpenRouteService requiere API key válida (ya configurada en `.env`)
- La API usa CORS permisivo para desarrollo

## Licencia

MIT
