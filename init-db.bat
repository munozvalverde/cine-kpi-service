@echo off
echo Esperando a que PostgreSQL esté listo...
timeout /t 10 /nobreak

echo Creando tablas...
docker exec -i cinema-kpi-db psql -U postgres -d cine_db < database\init.sql

echo Cargando datos de ejemplo...
docker exec -i cinema-kpi-db psql -U postgres -d cine_db < database\sample_data.sql

echo Base de datos inicializada correctamente!
pause
