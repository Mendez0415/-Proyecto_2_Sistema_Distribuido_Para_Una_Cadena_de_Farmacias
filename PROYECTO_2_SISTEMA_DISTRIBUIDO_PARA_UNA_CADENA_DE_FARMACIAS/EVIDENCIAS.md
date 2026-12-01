# Evidencias de réplica, respaldo, recuperación, migración, monitoreo y auditoría

Todas las pruebas se ejecutaron con Docker sobre los contenedores del proyecto.
No se requirió `sudo`: el usuario pertenece al grupo `docker`.

## Resumen

| Requerimiento | Evidencia | Resultado |
| --- | --- | --- |
| Réplica de streaming | `09_Replica_Migracion/evidencias/replica_configuracion_20261130_213308.txt` | Principal `nodo_1` y secundario `nodo_1_replica`; estado `streaming`, lag 0 bytes |
| Propagación de cambios | `09_Replica_Migracion/evidencias/replica_pruebas_20261130_213341.txt` | INSERT/UPDATE/DELETE visibles en el secundario en ~1 s |
| Caída del secundario | mismo archivo | El principal siguió escribiendo; el secundario se puso al día en ~1 s |
| Caída del principal | mismo archivo | El secundario solo permitió lectura (`read-only transaction`); se reconectó al volver |
| Respaldo completo | `08_Backup_Recuperacion/evidencias/respaldo_20261130_213431.txt` | 3 nodos en `.dump` y `.sql` + globales + SHA-256 |
| Restauración 1 | `08_Backup_Recuperacion/evidencias/restauracion_20261130_213437.txt` | `pg_restore` recuperó el cliente marcador y las FK |
| Restauración 2 | mismo archivo | `psql -f` recuperó el cliente marcador y las FK |
| Migración | `09_Replica_Migracion/evidencias/migracion_20261130_213535.txt` | Conteos y estructura idénticos; restricciones validadas |
| Monitoreo 1 | `10_Monitoreo_Auditoria/evidencias/mon_1_conexiones_20261130_213725.txt` | 7/100 conexiones, sesiones activas |
| Monitoreo 2 | `10_Monitoreo_Auditoria/evidencias/mon_2_actividad_20261130_213725.txt` | 99.53 % cache hit, 0 deadlocks |
| Monitoreo 3 | `10_Monitoreo_Auditoria/evidencias/mon_3_rendimiento_20261130_213725.txt` | `Seq Scan` 11.5 ms vs `Bitmap Index Scan` 1.24 ms |
| Monitoreo 4 | `10_Monitoreo_Auditoria/evidencias/mon_4_bloqueos_20261130_213725.txt` | Espera por `transactionid` y `lock_timeout` |
| Monitoreo 5 | `10_Monitoreo_Auditoria/evidencias/mon_5_disponibilidad_20261130_213725.txt` | Caída de `nodo_3` detectada y recuperada |
| Auditoría | `10_Monitoreo_Auditoria/evidencias/auditoria_eventos_20261130_213814.txt` | 14 eventos nuevos; 35 acumulados al momento |
| Botón eliminar usuario | `11_Pruebas/evidencias_eliminacion_20261130_214013.txt` | Usuario y sus 3 registros eliminados |
| Botón eliminar medicamento | mismo archivo | Eliminado de `medicamentos` e `inventarios` en los 3 nodos |
| Protección por ventas | mismo archivo | `ROLLBACK` y mensaje al intentar borrar usuario con ventas |
| Verificación final | `11_Pruebas/verificacion_final_20261130_214305.txt` | 7 contenedores activos, réplica `streaming` con lag 0, 3 nodos operativos y app con rutas de eliminación |

## Comandos reproducibles

```bash
cd PROYECTO_2_SISTEMA_DISTRIBUIDO_PARA_UNA_CADENA_DE_FARMACIAS/_Docker && docker compose up -d
cd ../08_Backup_Recuperacion && ./respaldar.sh && ./restaurar.sh
cd ../09_Replica_Migracion && ./configurar_replica.sh && ./probar_replica.sh && ./migrar.sh
cd ../10_Monitoreo_Auditoria && ./monitoreo.sh && ./generar_auditoria.sh
# Para la prueba de los botones, iniciar antes la app en el puerto 5001:
#   cd login_diseno && ../venv/bin/python -c "from app import app; app.run(port=5001)"
cd ../11_Pruebas && ./probar_eliminacion.sh
```
