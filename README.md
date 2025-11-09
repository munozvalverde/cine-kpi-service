# Cinema KPI Dashboard Microservice

A standalone Python microservice for cinema ticket sales analytics and KPI reporting with its own dedicated database.

## 🎯 Overview

This microservice provides real-time analytics and KPIs for cinema ticket sales. It operates independently from the main application with:

- **Separate Database**: Optimized PostgreSQL database for analytics
- **Sync Endpoints**: Receives data from main application via REST API
- **KPI Endpoints**: Provides analytics data to frontend dashboards
- **Real-time Updates**: Automatically updates when sales are completed

## 📊 Features

### KPI Endpoints (Read-Only)

- **Sales Overview** - Total sales, tickets, revenue, average price
- **Top Movies** - Best-selling movies by tickets and revenue
- **Sales Trends** - Daily/weekly/monthly sales analysis
- **Revenue Analysis** - By payment method, genre, room type
- **Operational Insights** - Peak hours, seller performance
- **Dashboard Summary** - Comprehensive overview

### Sync Endpoints (Write)

- **Sale Sync** - Receive completed sales from main app
- **Master Data Sync** - Genres, movies, rooms, sellers, screenings
- **Bulk Sync** - Initial data load and periodic synchronization

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
cd cinema-kpi-service
docker-compose up -d
```

This automatically:
- Creates separate KPI database (port 5433)
- Initializes schema and sample data
- Starts KPI service (port 8000)

Verify:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/kpis/sales
```

### Option 2: Manual Setup

```bash
# 1. Setup database
psql -U postgres -f database/init.sql

# 2. Setup Python
./setup.bat  # Windows
./setup.sh   # Linux/Mac

# 3. Configure
cp .env.example .env
# Edit .env with database credentials

# 4. Run
./run.bat    # Windows
./run.sh     # Linux/Mac
```

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 5 minutes
- **[INTEGRATION_GUIDE.md](integration/INTEGRATION_GUIDE.md)** - Integrate with main app
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment
- **[Database README](database/README.md)** - Database setup and maintenance

## 🔗 Integration

### 1. Database Setup

The KPI service uses a **separate database** optimized for analytics:

```bash
# Create KPI database
psql -U postgres -f database/init.sql
```

Tables: `kpi_sales`, `kpi_sale_details`, `kpi_movies`, `kpi_genres`, `kpi_rooms`, `kpi_sellers`, `kpi_screenings`

### 2. Sync Sales from Main App

When a ticket sale is completed in your main application, sync it to the KPI service:

**Spring Boot Example:**

```java
@Service
public class VentaServiceImpl {
    private final KpiSyncClient kpiSyncClient;
    
    public Venta save(Venta venta) {
        // Save to main database
        Venta saved = ventaRepository.save(venta);
        
        // Sync to KPI service (async)
        kpiSyncClient.syncSale(buildSyncDTO(saved))
            .subscribe();
        
        return saved;
    }
}
```

**API Call:**

```bash
POST http://localhost:8000/api/sync/sale
Content-Type: application/json

{
  "sale_id": 123,
  "sale_date": "2024-11-09T14:30:00",
  "total_amount": 150.00,
  "payment_method": "Tarjeta",
  "seller_id": 1,
  "customer_id": 101,
  "details": [
    {
      "detail_id": 456,
      "screening_id": 789,
      "seat_number": "A5",
      "unit_price": 75.00
    }
  ]
}
```

### 3. Display KPIs in Frontend

**Angular Example:**

```typescript
@Component({
  selector: 'app-dashboard',
  template: `
    <div *ngIf="kpis">
      <h2>Sales: {{kpis.total_sales}}</h2>
      <h2>Revenue: ${{kpis.total_revenue}}</h2>
      <h2>Avg Price: ${{kpis.average_ticket_price}}</h2>
    </div>
  `
})
export class DashboardComponent {
  kpis: any;
  
  constructor(private kpiService: KpiService) {}
  
  ngOnInit() {
    this.kpiService.getSalesKpis().subscribe(
      data => this.kpis = data
    );
  }
}
```

## 📡 API Endpoints

### KPI Endpoints (GET)

```
GET /api/kpis/sales                  # Sales overview
GET /api/kpis/top-movies             # Top-selling movies
GET /api/kpis/sales-by-day           # Daily trends
GET /api/kpis/revenue-by-payment     # Payment breakdown
GET /api/kpis/revenue-by-genre       # Genre breakdown
GET /api/kpis/revenue-by-room-type   # Room type breakdown
GET /api/kpis/peak-hours             # Peak hours
GET /api/kpis/seller-performance     # Seller metrics
GET /api/kpis/dashboard              # Complete summary
```

### Sync Endpoints (POST)

```
POST /api/sync/sale        # Sync completed sale (main endpoint)
POST /api/sync/genre       # Sync genre
POST /api/sync/movie       # Sync movie
POST /api/sync/room        # Sync room
POST /api/sync/seller      # Sync seller
POST /api/sync/screening   # Sync screening
POST /api/sync/bulk        # Bulk sync all data
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Main Application (JHipster)                 │
│                                                          │
│  ┌──────────┐         ┌─────────────────┐              │
│  │ Frontend │────────►│ VentaService    │              │
│  │ Angular  │         │ (Save Sale)     │              │
│  └────┬─────┘         └────────┬────────┘              │
│       │                        │                        │
│       │ GET KPIs               │ POST Sync              │
└───────┼────────────────────────┼────────────────────────┘
        │                        │
        ▼                        ▼
┌─────────────────────────────────────────────────────────┐
│           KPI Microservice (Python/FastAPI)              │
│                                                          │
│  ┌──────────────┐         ┌──────────────┐             │
│  │ KPI Endpoints│         │Sync Endpoints│             │
│  │ (Read)       │         │ (Write)      │             │
│  └──────────────┘         └──────────────┘             │
│                                                          │
│  ┌────────────────────────────────────────┐            │
│  │   KPI Database (PostgreSQL)             │            │
│  │   Separate, optimized for analytics     │            │
│  └────────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database access
- **PostgreSQL** - Separate analytics database
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server
- **Docker** - Containerization

## 📦 Project Structure

```
cinema-kpi-service/
├── app/
│   ├── main.py              # FastAPI app with all endpoints
│   ├── models.py            # KPI-optimized database models
│   ├── schemas.py           # Response schemas
│   ├── sync_schemas.py      # Sync request schemas
│   ├── config.py            # Configuration
│   ├── database.py          # Database connection
│   └── services/
│       ├── kpi_service.py   # KPI business logic
│       └── sync_service.py  # Sync business logic
├── database/
│   ├── init.sql             # Database schema
│   ├── sample_data.sql      # Sample data
│   └── README.md            # Database docs
├── integration/
│   ├── SpringBootClient.java      # Java client
│   ├── angular-kpi.service.ts     # Angular service
│   ├── VentaServiceImpl.java      # Integration example
│   └── INTEGRATION_GUIDE.md       # Full guide
├── tests/
├── .env.example
├── docker-compose.yml       # Includes separate DB
├── Dockerfile
├── requirements.txt
├── QUICKSTART.md
├── DEPLOYMENT.md
└── README.md
```

## 🔧 Configuration

### Environment Variables (.env)

```env
# Separate KPI Database
DATABASE_URL=postgresql://kpi_user:password@localhost:5433/cinema_kpi_db

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# CORS (allow main app)
CORS_ORIGINS=http://localhost:4200,http://localhost:8080
```

### Main App Configuration

**application.yml (Spring Boot):**
```yaml
kpi:
  service:
    url: http://localhost:8000
```

**environment.ts (Angular):**
```typescript
export const environment = {
  kpiServiceUrl: 'http://localhost:8000/api/kpis'
};
```

## 📖 API Documentation

Interactive API docs available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

```bash
# Run tests
pytest

# Test endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/kpis/sales
curl http://localhost:8000/api/kpis/top-movies?limit=5
```

## 🚢 Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for:
- Docker deployment
- Kubernetes deployment
- Production configuration
- Monitoring and scaling
- Backup strategies

## 🤝 Integration Examples

Full integration code provided in `integration/` folder:
- `SpringBootClient.java` - Java REST client
- `VentaServiceImpl.java` - Service integration example
- `angular-kpi.service.ts` - Angular service
- `INTEGRATION_GUIDE.md` - Complete guide

## 📝 License

MIT

## 💬 Support

- Check API docs: http://localhost:8000/docs
- Review integration guide: `integration/INTEGRATION_GUIDE.md`
- Database setup: `database/README.md`
