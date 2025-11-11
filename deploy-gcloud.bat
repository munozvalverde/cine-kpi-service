@echo off
echo ========================================
echo Despliegue en Google Cloud
echo ========================================
echo.

REM Configurar variables
set PROJECT_ID=tu-proyecto-id
set REGION=us-central1
set SERVICE_NAME=cinema-kpi-service
set DB_INSTANCE=cinema-kpi-db

echo 1. Configurando proyecto...
gcloud config set project %PROJECT_ID%

echo.
echo 2. Habilitando APIs necesarias...
gcloud services enable run.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable cloudbuild.googleapis.com

echo.
echo 3. Creando instancia de Cloud SQL (PostgreSQL)...
echo Esto puede tomar varios minutos...
gcloud sql instances create %DB_INSTANCE% ^
    --database-version=POSTGRES_15 ^
    --tier=db-f1-micro ^
    --region=%REGION% ^
    --root-password=tu-password-seguro

echo.
echo 4. Creando base de datos...
gcloud sql databases create cine_db --instance=%DB_INSTANCE%

echo.
echo 5. Obteniendo connection string...
gcloud sql instances describe %DB_INSTANCE% --format="value(connectionName)"

echo.
echo 6. Construyendo y desplegando en Cloud Run...
gcloud builds submit --config cloudbuild.yaml

echo.
echo ========================================
echo Despliegue completado!
echo ========================================
echo.
echo Proximos pasos:
echo 1. Configura la variable DATABASE_URL en Cloud Run con tu connection string
echo 2. Ejecuta los scripts SQL para inicializar la base de datos
echo 3. Genera datos de prueba si es necesario
echo.
pause
