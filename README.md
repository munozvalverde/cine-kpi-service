# Cinema KPI Service

Microservicio de análisis de KPIs para ventas de tickets de cine.

## 🚀 Características

- Dashboard interactivo con gráficos en tiempo real
- KPIs de ventas, tickets e ingresos
- Análisis por películas, géneros, salas y vendedores
- Comparación temporal (diaria y mensual)
- API REST completa con documentación Swagger
- Endpoints de sincronización de datos

## 📋 Requisitos

- Python 3.11+
- PostgreSQL 15+
- Docker y Docker Compose (opcional)

## 🐳 Instalación con Docker

### 1. Clonar el repositorio
```bash
git clone <repository-url>
cd cinema-kpi-service
```

### 2. Iniciar los servicios
```bash
docker-compose up -d
```

Esto iniciará:
- PostgreSQL en el puerto 5432
- API en el puerto 8000

### 3. Acceder al dashboard
```
http://localhost:8000
```

### 4. Documentación de la API
```
http://localhost:8000/docs
```

## 💻 Instalación sin Docker

### 1. Crear entorno virtual
```bash
python -m venv venv
venv\Scripts\activate.bat  # Windows
source venv/bin/activate   # Linux/Mac
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar base de datos
Edita el archivo `.env`:
```env
DATABASE_URL=postgresql://postgres:12345678@localhost:5432/cine_db
```

### 4. Crear base de datos
```bash
psql -U postgres -c "CREATE DATABASE cine_db;"
psql -U postgres -d cine_db -f database/init.sql
psql -U postgres -d cine_db -f database/sample_data.sql
```

### 5. Ejecutar el servicio
```bash
python -m app.main
```

## 📊 Generar Datos de Prueba

Para poblar la base de datos con datos de prueba:

```bash
python scripts/populate_db.py
```

Esto generará:
- 10 géneros
- 50 películas
- 10 salas
- 30 vendedores
- ~1200 funciones
- 5000 ventas

## 🔧 Comandos Docker Útiles

### Ver logs
```bash
docker-compose logs -f app
```

### Reiniciar servicios
```bash
docker-compose restart
```

### Detener servicios
```bash
docker-compose down
```

### Detener y eliminar volúmenes
```bash
docker-compose down -v
```

### Reconstruir imagen
```bash
docker-compose build --no-cache
docker-compose up -d
```

## 📡 Endpoints Principales

### KPIs
- `GET /api/kpis/sales` - KPIs generales de ventas
- `GET /api/kpis/sales-by-day` - Ventas por día
- `GET /api/kpis/sales-by-month` - Comparación mensual
- `GET /api/kpis/top-movies` - Películas más vendidas
- `GET /api/kpis/revenue-by-payment` - Ingresos por método de pago
- `GET /api/kpis/revenue-by-genre` - Ingresos por género
- `GET /api/kpis/revenue-by-room-type` - Ingresos por tipo de sala
- `GET /api/kpis/peak-hours` - Horas pico de ventas
- `GET /api/kpis/seller-performance` - Rendimiento de vendedores
- `GET /api/kpis/dashboard` - Resumen completo

### Sincronización
- `POST /api/sync/genre` - Sincronizar género
- `POST /api/sync/movie` - Sincronizar película
- `POST /api/sync/room` - Sincronizar sala
- `POST /api/sync/seller` - Sincronizar vendedor
- `POST /api/sync/screening` - Sincronizar función
- `POST /api/sync/sale` - Sincronizar venta
- `POST /api/sync/bulk` - Sincronización masiva

## 🎨 Dashboard

El dashboard incluye:
- 4 tarjetas KPI principales
- 8 gráficos interactivos
- Filtros por período (7, 30, 60, 90, 180 días)
- Selector de día específico
- Gráficos scrolleables para grandes volúmenes de datos

## 🛠️ Tecnologías

- **FastAPI** - Framework web
- **SQLAlchemy** - ORM
- **PostgreSQL** - Base de datos
- **Pydantic** - Validación de datos
- **Altair/Vega-Lite** - Visualización de datos
- **Faker** - Generación de datos de prueba
- **Docker** - Contenedorización

## 📝 Licencia

MIT
