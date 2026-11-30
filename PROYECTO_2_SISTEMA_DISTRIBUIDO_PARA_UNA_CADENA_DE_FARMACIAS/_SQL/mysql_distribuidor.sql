-- Segunda fuente (multibase): sistema de compras del distribuidor externo.
-- Se puede ejecutar varias veces.
CREATE DATABASE IF NOT EXISTS distribuidor_ext;
USE distribuidor_ext;

DROP TABLE IF EXISTS precios_proveedor;
CREATE TABLE precios_proveedor (
    id_precio      INT AUTO_INCREMENT PRIMARY KEY,
    sustancia      VARCHAR(100) NOT NULL,
    proveedor      VARCHAR(100) NOT NULL,
    precio_compra  DECIMAL(10,2) NOT NULL CHECK (precio_compra > 0),
    entrega_dias   TINYINT NOT NULL,
    disponible     TINYINT(1) NOT NULL DEFAULT 1,
    actualizado    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO precios_proveedor (sustancia, proveedor, precio_compra, entrega_dias, disponible) VALUES
 ('PARACETAMOL 500MG',    'Distribuidora Farma del Sureste', 22.00, 2, 1),
 ('IBUPROFENO 400MG',     'Distribuidora Farma del Sureste', 33.50, 2, 1),
 ('AMOXICILINA 500MG',    'Laboratorios Medix',              61.00, 3, 1),
 ('AZITROMICINA 500MG',   'Laboratorios Medix',              96.00, 5, 0),
 ('LORATADINA 10MG',      'Geomed',                          26.00, 4, 1),
 ('OMEPRAZOL 20MG',       'Geomed',                          38.00, 4, 1),
 ('NAPROXENO 250MG',      'Distribuidora Farma del Sureste', 49.00, 2, 1),
 ('VITAMINA C 1G',        'Geomed',                          57.00, 6, 1),
 ('CIPROFLOXACINO 500MG', 'Laboratorios Medix',              78.00, 3, 1),
 ('METFORMINA 850MG',     'Laboratorios Medix',              41.00, 3, 1);

-- El usuario de solo lectura que usa la app
GRANT SELECT ON distribuidor_ext.* TO 'lector_ext'@'%';
FLUSH PRIVILEGES;
