# Guía de Despliegue en Google Cloud

## Requisitos Previos

1. **Cuenta de Google Cloud** con facturación habilitada
2. **Google Cloud SDK** instalado: https://cloud.google.com/sdk/docs/install
3. **Proyecto de GCP** creado

## Opción 1: Despliegue Automático con Cloud Build

### 1. Configurar el proyecto

```bash
# Iniciar sesión
gcloud auth login

# Configurar proyecto (reemplaza con tu PROJECT_ID)
gcloud config set project TU-PROJECT-ID

# Habilitar APIs
gcloud services enable run.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### 2. Crear Cloud SQL (PostgreSQL)

```bash
# Crear instancia (tarda ~5 minutos)
gcloud sql instances create cinema-kpi-db \
    --database-version=POSTGRES_15 \
    --tier=db-f1-micro \
    --region=us-central1 \
    --root-password=TU-PASSWORD-SEGURO

# Crear base de datos
gcloud sql databases create cine_db --instance=cinema-kpi-db

# Obtener connection string
gcloud sql instances describe cinema-kpi-db --format="value(connectionName)"
```

### 3. Desplegar la aplicación

```bash
# Construir y desplegar
gcloud builds submit --config cloudbuild.yaml
```

### 4. Configurar variables de entorno

```bash
# Obtener el connection string de Cloud SQL
CONNECTION_NAME=$(gcloud sql instances describe cinema-kpi-db --format="value(connectionName)")

# Actualizar Cloud Run con la variable de entorno
gcloud run services update cinema-kpi-service \
    --region=us-central1 \
    --set-env-vars="DATABASE_URL=postgresql://postgres:TU-PASSWORD@/cine_db?host=/cloudsql/$CONNECTION_NAME"
```

### 5. Conectar Cloud Run con Cloud SQL

```bash
gcloud run services update cinema-kpi-service \
    --region=us-central1 \
    --add-cloudsql-instances=cinema-kpi-db
```

## Opción 2: Despliegue Manual con Cloud Run

### 1. Construir la imagen

```bash
# Construir imagen
docker build -t gcr.io/TU-PROJECT-ID/cinema-kpi-service .

# Subir a Container Registry
docker push gcr.io/TU-PROJECT-ID/cinema-kpi-service
```

### 2. Desplegar en Cloud Run

```bash
gcloud run deploy cinema-kpi-service \
    --image gcr.io/TU-PROJECT-ID/cinema-kpi-service \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --add-cloudsql-instances=cinema-kpi-db \
    --set-env-vars="DATABASE_URL=postgresql://postgres:PASSWORD@/cine_db?host=/cloudsql/PROJECT:REGION:cinema-kpi-db"
```

## Inicializar Base de Datos

### Opción A: Usando Cloud SQL Proxy

```bash
# Descargar Cloud SQL Proxy
curl -o cloud-sql-proxy https://storage.googleapis.com/cloud-sql-connectors/cloud-sql-proxy/v2.8.0/cloud-sql-proxy.windows.amd64.exe

# Conectar
cloud-sql-proxy TU-PROJECT-ID:us-central1:cinema-kpi-db

# En otra terminal, ejecutar scripts
psql "host=127.0.0.1 port=5432 sslmode=disable user=postgres dbname=cine_db" < database/init.sql
psql "host=127.0.0.1 port=5432 sslmode=disable user=postgres dbname=cine_db" < database/sample_data.sql
```

### Opción B: Desde Cloud Console

1. Ve a Cloud SQL en la consola
2. Selecciona tu instancia `cinema-kpi-db`
3. Ve a "Databases" y selecciona `cine_db`
4. Usa el editor SQL para ejecutar los scripts manualmente

## Generar Datos de Prueba

```bash
# Obtener la URL del servicio
SERVICE_URL=$(gcloud run services describe cinema-kpi-service --region=us-central1 --format="value(status.url)")

# Ejecutar script de población (necesitas crear un endpoint para esto)
curl -X POST $SERVICE_URL/api/admin/populate-db
```

O crea un Cloud Run Job:

```bash
gcloud run jobs create populate-db \
    --image gcr.io/TU-PROJECT-ID/cinema-kpi-service \
    --region us-central1 \
    --add-cloudsql-instances=cinema-kpi-db \
    --set-env-vars="DATABASE_URL=postgresql://postgres:PASSWORD@/cine_db?host=/cloudsql/PROJECT:REGION:cinema-kpi-db" \
    --command="python,-m,scripts.populate_db"

# Ejecutar el job
gcloud run jobs execute populate-db --region=us-central1
```

## Costos Estimados

- **Cloud Run**: ~$0 (capa gratuita: 2M requests/mes)
- **Cloud SQL (db-f1-micro)**: ~$7-10/mes
- **Container Registry**: ~$0.10/GB/mes

**Total estimado**: ~$10/mes

## Optimizaciones de Costo

1. **Usar Cloud SQL Serverless**: Pausa automáticamente cuando no se usa
2. **Configurar auto-scaling**: Mínimo 0 instancias en Cloud Run
3. **Usar Cloud Storage**: Para backups en lugar de snapshots

## Monitoreo

```bash
# Ver logs
gcloud run services logs read cinema-kpi-service --region=us-central1

# Ver métricas
gcloud run services describe cinema-kpi-service --region=us-central1
```

## Actualizar el Servicio

```bash
# Reconstruir y redesplegar
gcloud builds submit --config cloudbuild.yaml
```

## Eliminar Recursos

```bash
# Eliminar Cloud Run
gcloud run services delete cinema-kpi-service --region=us-central1

# Eliminar Cloud SQL
gcloud sql instances delete cinema-kpi-db

# Eliminar imágenes
gcloud container images delete gcr.io/TU-PROJECT-ID/cinema-kpi-service
```

## Troubleshooting

### Error de conexión a la base de datos
- Verifica que Cloud SQL esté conectado a Cloud Run
- Revisa el formato del DATABASE_URL
- Confirma que la contraseña sea correcta

### Timeout en Cloud Run
- Aumenta el timeout: `--timeout=300`
- Aumenta la memoria: `--memory=512Mi`

### Error 403
- Verifica que el servicio permita acceso no autenticado
- Revisa los permisos de IAM

## Seguridad

1. **Cambiar contraseñas por defecto**
2. **Configurar VPC** para Cloud SQL
3. **Habilitar SSL** en conexiones
4. **Usar Secret Manager** para credenciales
5. **Configurar CORS** apropiadamente
6. **Habilitar Cloud Armor** para protección DDoS

## Dominio Personalizado

```bash
# Mapear dominio
gcloud run domain-mappings create \
    --service cinema-kpi-service \
    --domain tu-dominio.com \
    --region us-central1
```
