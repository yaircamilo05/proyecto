-- seed.sql
-- Datos iniciales para el sistema de gestión de tiendas y rutas
-- Ubicaciones reales en Manizales, Colombia

-- Limpiar tablas existentes
TRUNCATE TABLE routes, products, stores RESTART IDENTITY CASCADE;

-- =====================================================
-- TIENDAS EN MANIZALES
-- =====================================================

INSERT INTO stores (nombre, direccion, latitud, longitud) VALUES
('Tienda Centro', 'Calle 22 #23-45, Centro, Manizales', 5.0689, -75.5174),
('Tienda Milán', 'Carrera 23 #65-78, Milán, Manizales', 5.0528, -75.4897),
('Tienda Cable Plaza', 'Avenida Santander, Cable Plaza, Manizales', 5.0538, -75.4836),
('Tienda Chipre', 'Carrera 23 #71-50, Chipre, Manizales', 5.0498, -75.4868),
('Tienda Palermo', 'Calle 48 #23B-15, Palermo, Manizales', 5.0445, -75.4915);

-- =====================================================
-- PRODUCTOS
-- =====================================================

-- Productos para Tienda Centro
INSERT INTO products (nombre, descripcion, precio, id_tienda) VALUES
('Café Premium 500g', 'Café colombiano de alta calidad cultivado en la región', 25000, 1),
('Aguardiente Cristal 750ml', 'Aguardiente tradicional caldense', 35000, 1);

-- Productos para Tienda Milán
INSERT INTO products (nombre, descripcion, precio, id_tienda) VALUES
('Panela Redonda 1kg', 'Panela orgánica producida en Manizales', 8000, 2),
('Arequipe La Constancia 450g', 'Arequipe artesanal tradicional', 12000, 2);

-- Productos para Tienda Cable Plaza
INSERT INTO products (nombre, descripcion, precio, id_tienda) VALUES
('Queso Campesino 500g', 'Queso fresco de producción local', 18000, 3),
('Chorizo Santarrosano 1kg', 'Chorizo artesanal de la región', 32000, 3);

-- Productos para Tienda Chipre
INSERT INTO products (nombre, descripcion, precio, id_tienda) VALUES
('Miel de Abejas 250ml', 'Miel pura de abejas de la zona cafetera', 22000, 4),
('Bocadillo Veleño 500g', 'Bocadillo de guayaba tradicional', 15000, 4);

-- Productos para Tienda Palermo
INSERT INTO products (nombre, descripcion, precio, id_tienda) VALUES
('Cerveza Póker Lata 355ml', 'Cerveza colombiana premium', 3500, 5),
('Ron Viejo de Caldas 750ml', 'Ron añejo de tradición caldense', 45000, 5);

-- =====================================================
-- RUTA DE EJEMPLO
-- =====================================================

-- Ruta que visita las 5 tiendas en orden óptimo
-- Fecha planeada: un día en el futuro
INSERT INTO routes (fecha_planeada, tiendas_ids, orden_optimo, distancia_total, duracion_total, created_at) 
VALUES (
    '2025-11-25 08:00:00',
    '[1, 2, 3, 4, 5]',
    '[1, 2, 3, 4, 5]',
    12500.0,  -- ~12.5 km (estimado)
    1800.0,   -- ~30 minutos (estimado)
    NOW()
);

-- =====================================================
-- VERIFICACIÓN
-- =====================================================

-- Contar registros insertados
SELECT 'Stores' AS tabla, COUNT(*) AS total FROM stores
UNION ALL
SELECT 'Products' AS tabla, COUNT(*) AS total FROM products
UNION ALL
SELECT 'Routes' AS tabla, COUNT(*) AS total FROM routes;
