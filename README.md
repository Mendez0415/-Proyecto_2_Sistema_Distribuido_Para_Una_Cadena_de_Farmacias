# PROYECTO-2.-SISTEMA-DISTRIBUIDO-PARA-UNA-CADENA-DE-FARMACIAS-

Proyecto Integral de la materia Tópicos de Bases de Datos · Cadena de farmacias **Yza**.

## Estructura

- `_Docker/docker-compose.yml`: 3 nodos PostgreSQL (Norte 5433, Centro 5434, Sur 5435), pgAdmin 5050, réplica del Norte (5436), base de migración (5437) y MySQL externo (3307).
- `_SQL/`: scripts re-ejecutables con el esquema, catálogos e índices de cada nodo.
- `login_diseno/`: aplicación Flask de autenticación, dashboards por perfil,
  gestión de roles y punto de venta.
- `08_Backup_Recuperacion/`: respaldos `.dump`/`.sql`, restauración y comparación de registros.
- `09_Replica_Migracion/`: réplica de streaming, pruebas y migración completa.
- `10_Monitoreo_Auditoria/`: 5 evidencias de monitoreo y generación de eventos de auditoría.
- `11_Pruebas/`: prueba automatizada de los botones de eliminación.

## Puesta en marcha

```bash
# 1) Levantar los nodos
cd PROYECTO_2_SISTEMA_DISTRIBUIDO_PARA_UNA_CADENA_DE_FARMACIAS/_Docker
docker compose up -d

# 2) Ejecutar el SQL de cada nodo (nodo_1_norte.sql, nodo_2_centro.sql, nodo_3_sur.sql)

# 3) Sembrar datos de prueba
cd ../../login_diseno
python seed_datos.py

# 4) Arrancar la app
python app.py
```

Contraseña de prueba para todos los usuarios: `Yza2026!`

| Usuario | Puesto | Rol | Sucursal |
| --- | --- | --- | --- |
| `admin_yza` | Gerente | Administrador | Centro |
| `gerente_norte` / `gerente_centro` / `gerente_sur` | Gerente | Gerente | Norte / Centro / Sur |
| `operador_norte` / `operador_centro` / `operador_sur` | Cajero | Operador | Norte / Centro / Sur |
| `auditor_yza` | Almacenista | Auditor | Centro |
| `consulta_yza` | Farmacéutico | Consulta | Centro |

## Dashboards por rol

Cada rol tiene un menú y una vista de resumen propia (`login_diseno/perfiles.py`):

- **Administrador**: centro de control, estado de los 3 nodos, auditoría y gestión de usuarios.
- **Gerente**: indicadores, ventas y gestión de roles de menor rango en su sucursal.
- **Operador**: punto de venta funcional, buscador de medicamentos y "Mis compras".
- **Auditor**: bitácora de cambios, control de stock e inventario.
- **Consulta**: catálogo y disponibilidad en modo solo lectura.

Los datos se consultan en el nodo de la sucursal del usuario; si la base no está
disponible, la interfaz muestra datos de ejemplo señalados con el chip
**"Datos de ejemplo"** (`login_diseno/datos_dashboard.py`). La interfaz reutiliza
los colores del login existente; no se requiere ningún archivo de Figma.

## Funcionalidades operativas

- **Gestión de roles**: el Administrador puede asignar o dar de baja cualquier
  rol en los 3 nodos, excepto el suyo propio. El Gerente solo puede gestionar a Operadores,
  Auditores y Consulta; están bloqueados otros Gerentes, el Administrador y su
  propio usuario. Dar de baja desactiva el acceso y "Activar" lo reactiva.
- **Ventas**: el punto de venta muestra los medicamentos con existencias, crea
  la venta y su detalle, descuenta el inventario en la misma transacción y
  refleja el resultado en "Mis compras". Los productos con receta piden
  cliente, médico y cédula profesional.
- **Cierre de sesión**: se accede desde el icono de perfil en la esquina
  superior derecha. Muestra una confirmación con **Aceptar** y **Cancelar**;
  el botón anterior del menú lateral fue eliminado.
- **Edición de usuarios**: botón **Editar** por usuario (Administrador o Gerente
  según jerarquía, nunca uno mismo ni rango igual/superior). Permite cambiar
  nombre, correo, puesto, nombre de usuario, rol y, opcionalmente, restablecer
  la contraseña (dejarla en blanco conserva la actual). Se valida unicidad de
  usuario y correo en la sucursal y se mantienen las reglas de roles asignables.
- **Edición de medicamentos**: el Administrador tiene un botón **Editar** en el
  inventario. Permite cambiar nombre, nombre comercial, categoría, proveedor,
  precio unitario, stock mínimo y si requiere receta. El cambio se aplica en una
  transacción multinodo a los 3 nodos (el catálogo es idéntico en la red) y se
  sincroniza el stock mínimo en `inventarios`; las existencias no se modifican.
  Se valida que no exista otro medicamento con el mismo nombre + nombre comercial
  y se registra auditoría (`UPDATE` sobre `medicamentos`).
- **Eliminación de usuarios**: el Administrador o el Gerente (según jerarquía)
  tienen un botón **Eliminar** que borra credenciales, rol y empleado en una
  transacción. No permite borrar el propio usuario ni a alguien de rango igual
  o superior. Si el usuario tiene ventas, se rechaza y se conserva el histórico
  (usar **Dar de baja**).
- **Eliminación de medicamentos**: el Administrador tiene un botón **Eliminar**
  en el inventario. Borra el medicamento y su inventario en los 3 nodos en una
  transacción multinodo; si tiene ventas o recetas, se rechaza.

## Réplica, respaldo, recuperación, migración, monitoreo y auditoría

Los requerimientos 12 a 16 del PDF están implementados con scripts
re-ejecutables y evidencia real en las carpetas `08_` a `11_`. Docker funciona
con el usuario actual (grupo `docker`), **no se necesita `sudo`**.

```bash
# Nodos base + pgAdmin + MySQL
cd PROYECTO_2_SISTEMA_DISTRIBUIDO_PARA_UNA_CADENA_DE_FARMACIAS/_Docker
docker compose up -d

# 08: respaldo y recuperación
cd ../08_Backup_Recuperacion
./respaldar.sh
./restaurar.sh

# 09: réplica de streaming + migración
cd ../09_Replica_Migracion
./configurar_replica.sh
./probar_replica.sh
./migrar.sh

# 10: 5 evidencias de monitoreo + bitácora de auditoría
cd ../10_Monitoreo_Auditoria
./monitoreo.sh
./generar_auditoria.sh

# 11: prueba de los botones de eliminación (con la app Flask en el puerto 5001)
cd ../11_Pruebas
./probar_eliminacion.sh
```

| Componente | Contenedor | Puerto host | Evidencia |
| --- | --- | --- | --- |
| Nodo Norte | `nodo_1` | 5433 | `08_Backup_Recuperacion/` |
| Nodo Centro | `nodo_2` | 5434 | `08_Backup_Recuperacion/` |
| Nodo Sur | `nodo_3` | 5435 | `08_Backup_Recuperacion/` |
| Réplica del Norte | `nodo_1_replica` | 5436 | `09_Replica_Migracion/evidencias/` |
| Migración destino | `nodo_migracion` | 5437 | `09_Replica_Migracion/evidencias/` |
| Monitoreo y auditoría | `nodo_1` | 5433 | `10_Monitoreo_Auditoria/evidencias/` |

Resultados principales:

- **Réplica**: `streaming`, `lag_bytes = 0`; los INSERT/UPDATE/DELETE se
  propagaron en ~1 s. Si cae el secundario, el principal sigue escribiendo; si
  cae el principal, el secundario solo permite lectura y se reconecta al volver.
- **Respaldo**: 3 nodos respaldados en `.dump` y `.sql`, con checksums. La
  restauración recuperó el cliente marcador y coincidieron los conteos y las FK.
- **Migración**: 13 tablas, 18 FK, 24 CHECK, 32 índices y 15 triggers idénticos;
  conteos iguales y restricciones probadas con operaciones inválidas.
- **Monitoreo**: 5 evidencias (conexiones, actividad, rendimiento,
  bloqueos y disponibilidad). Se detectó que `fecha_hora::date` evita el índice:
  11.5 ms vs 1.24 ms al reescribir como rango.
- **Auditoría**: 14 eventos nuevos en una ejecución y 35 acumulados al momento
  de la evidencia, con usuario, fecha, operación, tabla, registro y valores
  anterior/nuevo.
