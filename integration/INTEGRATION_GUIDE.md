# Integration Guide

## Overview

This guide explains how to integrate the KPI microservice with your main Cinema application.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Main Application                          │
│                  (JHipster/Spring Boot)                      │
│                                                              │
│  ┌──────────────┐         ┌─────────────────────┐          │
│  │   Frontend   │────────►│   Backend Service   │          │
│  │   (Angular)  │         │   (VentaService)    │          │
│  └──────────────┘         └──────────┬──────────┘          │
│         │                             │                      │
│         │                             │ Sync on Save        │
│         │                             ▼                      │
│         │                  ┌─────────────────────┐          │
│         │                  │  KpiSyncClient      │          │
│         │                  └──────────┬──────────┘          │
└─────────┼─────────────────────────────┼───────────────────┘
          │                             │
          │ HTTP GET                    │ HTTP POST
          │ (Read KPIs)                 │ (Sync Data)
          │                             │
          ▼                             ▼
┌─────────────────────────────────────────────────────────────┐
│                  KPI Microservice                            │
│                  (Python/FastAPI)                            │
│                                                              │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │  KPI Endpoints   │         │  Sync Endpoints  │         │
│  │  (Read-Only)     │         │  (Write)         │         │
│  └──────────────────┘         └──────────────────┘         │
│                                                              │
│  ┌──────────────────────────────────────────────┐          │
│  │         KPI Database (PostgreSQL)             │          │
│  │         (Separate from main DB)               │          │
│  └──────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

## Setup Steps

### 1. Database Setup

Create the KPI database:

```bash
cd cinema-kpi-service/database
psql -U postgres -f init.sql
```

See `database/README.md` for detailed instructions.

### 2. Start KPI Service

```bash
cd cinema-kpi-service
./setup.bat  # Windows
./setup.sh   # Linux/Mac

# Edit .env with database credentials
./run.bat    # Windows
./run.sh     # Linux/Mac
```

Or with Docker:

```bash
docker-compose up -d
```

### 3. Integrate with Spring Boot Backend

#### A. Add WebClient Dependency (if not present)

```xml
<!-- pom.xml -->
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-webflux</artifactId>
</dependency>
```

#### B. Add KpiSyncClient

Copy `integration/SpringBootClient.java` to your project:

```
src/main/java/com/cinema/integration/KpiSyncClient.java
```

#### C. Configure WebClient Bean

```java
@Configuration
public class WebClientConfig {
    
    @Bean
    public WebClient.Builder webClientBuilder() {
        return WebClient.builder()
            .defaultHeader(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE);
    }
}
```

#### D. Update VentaService

Modify your `VentaServiceImpl` to sync sales:

```java
@Service
@Transactional
public class VentaServiceImpl implements VentaService {
    
    private final VentaRepository ventaRepository;
    private final KpiSyncClient kpiSyncClient;
    
    public VentaServiceImpl(
        VentaRepository ventaRepository,
        KpiSyncClient kpiSyncClient
    ) {
        this.ventaRepository = ventaRepository;
        this.kpiSyncClient = kpiSyncClient;
    }
    
    public Venta save(Venta venta) {
        // Save to main database
        Venta savedVenta = ventaRepository.save(venta);
        
        // Sync to KPI service (async, non-blocking)
        syncToKpiService(savedVenta);
        
        return savedVenta;
    }
    
    private void syncToKpiService(Venta venta) {
        // Build and send sync request
        // See VentaServiceImpl.java for full implementation
    }
}
```

#### E. Configure application.yml

```yaml
kpi:
  service:
    url: http://localhost:8000
```

### 4. Integrate with Angular Frontend

#### A. Add KPI Service

Copy `integration/angular-kpi.service.ts` to your Angular project:

```
src/main/webapp/app/services/kpi.service.ts
```

#### B. Update Environment

Add to `src/main/webapp/app/environments/environment.ts`:

```typescript
export const environment = {
  production: false,
  kpiServiceUrl: 'http://localhost:8000/api/kpis'
};
```

#### C. Create Dashboard Component

```typescript
import { Component, OnInit } from '@angular/core';
import { KpiService, DashboardSummary } from '../services/kpi.service';

@Component({
  selector: 'app-kpi-dashboard',
  templateUrl: './kpi-dashboard.component.html'
})
export class KpiDashboardComponent implements OnInit {
  dashboardData?: DashboardSummary;
  loading = false;

  constructor(private kpiService: KpiService) {}

  ngOnInit(): void {
    this.loadDashboard();
  }

  loadDashboard(): void {
    this.loading = true;
    this.kpiService.getDashboardSummary(30).subscribe({
      next: (data) => {
        this.dashboardData = data;
        this.loading = false;
      },
      error: (error) => {
        console.error('Error loading dashboard:', error);
        this.loading = false;
      }
    });
  }
}
```

## Data Sync Flow

### When a Sale is Created

1. **Frontend** → User completes ticket purchase
2. **Backend** → `VentaService.save()` saves to main database
3. **Backend** → `KpiSyncClient.syncSale()` sends data to KPI service
4. **KPI Service** → Receives and stores in KPI database
5. **Frontend** → Dashboard automatically shows updated KPIs

### Initial Data Load

For existing data, use the bulk sync endpoint:

```bash
# Call from your main application
POST http://localhost:8000/api/sync/bulk

{
  "genres": [...],
  "movies": [...],
  "rooms": [...],
  "sellers": [...],
  "screenings": [...],
  "sales": [...]
}
```

## API Endpoints

### Sync Endpoints (Called by Main App)

- `POST /api/sync/sale` - Sync a single sale (most important)
- `POST /api/sync/genre` - Sync a genre
- `POST /api/sync/movie` - Sync a movie
- `POST /api/sync/room` - Sync a room
- `POST /api/sync/seller` - Sync a seller
- `POST /api/sync/screening` - Sync a screening
- `POST /api/sync/bulk` - Bulk sync multiple entities

### KPI Endpoints (Called by Frontend)

- `GET /api/kpis/sales` - Sales overview
- `GET /api/kpis/top-movies` - Top-selling movies
- `GET /api/kpis/sales-by-day` - Daily trends
- `GET /api/kpis/revenue-by-payment` - Payment method breakdown
- `GET /api/kpis/revenue-by-genre` - Genre breakdown
- `GET /api/kpis/revenue-by-room-type` - Room type breakdown
- `GET /api/kpis/peak-hours` - Peak hours analysis
- `GET /api/kpis/seller-performance` - Seller metrics
- `GET /api/kpis/dashboard` - Complete dashboard summary

## Testing

### 1. Test KPI Service

```bash
# Health check
curl http://localhost:8000/health

# Test sync endpoint
curl -X POST http://localhost:8000/api/sync/genre \
  -H "Content-Type: application/json" \
  -d '{"genre_id": 1, "name": "Acción"}'
```

### 2. Test from Main App

```java
// In a test or controller
@Autowired
private KpiSyncClient kpiSyncClient;

public void testSync() {
    var genre = new GenreSyncDTO(1L, "Acción");
    kpiSyncClient.syncGenre(genre.genre_id(), genre.name())
        .subscribe(response -> 
            System.out.println("Sync result: " + response.message())
        );
}
```

### 3. Test Frontend

```typescript
// In component or test
this.kpiService.getSalesKpis().subscribe(
  data => console.log('Sales KPIs:', data),
  error => console.error('Error:', error)
);
```

## Troubleshooting

### Connection Refused

- Verify KPI service is running: `curl http://localhost:8000/health`
- Check firewall settings
- Verify URL in configuration

### Data Not Syncing

- Check KPI service logs
- Verify database connection
- Ensure foreign key dependencies (genre before movie, etc.)

### CORS Errors

Update KPI service `.env`:

```env
CORS_ORIGINS=http://localhost:4200,http://localhost:8080
```

## Production Deployment

1. **Deploy KPI Service** independently (Docker, Kubernetes, etc.)
2. **Update URLs** in main app configuration
3. **Add Authentication** (JWT, API keys)
4. **Enable HTTPS**
5. **Set up Monitoring** (logs, metrics, alerts)
6. **Configure Backups** for KPI database

## Best Practices

1. **Async Sync** - Don't block main transactions waiting for KPI sync
2. **Error Handling** - Log sync failures but don't fail main operations
3. **Retry Logic** - Implement retry for failed syncs
4. **Monitoring** - Track sync success/failure rates
5. **Data Validation** - Validate data before syncing
6. **Idempotency** - Sync operations should be idempotent (safe to retry)

## Support

For issues or questions:
- Check API documentation: http://localhost:8000/docs
- Review logs in KPI service
- Verify database connectivity
