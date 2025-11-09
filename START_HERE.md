# 🚀 START HERE - Cinema KPI Microservice

## What You Have

A complete, production-ready Python microservice for cinema KPI analytics with:

✅ **Separate Database** - Optimized PostgreSQL database (port 5433)
✅ **Sync Endpoints** - Receive sales data from main app (POST /api/sync/*)
✅ **KPI Endpoints** - Provide analytics to frontend (GET /api/kpis/*)
✅ **Integration Code** - Ready-to-use Spring Boot and Angular code
✅ **Full Documentation** - Setup, integration, and deployment guides

## 🎯 Quick Start (5 Minutes)

### Step 1: Start the Service

```bash
cd cinema-kpi-service
docker-compose up -d
```

This creates:
- **KPI Database** on `localhost:5433`
- **KPI Service** on `http://localhost:8000`

### Step 2: Verify It's Running

Open in browser: **http://localhost:8000/docs**

Or test with curl:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/kpis/sales
```

### Step 3: Test with Sample Data

The service includes sample data. Try these endpoints:

```bash
# Get sales overview
curl http://localhost:8000/api/kpis/sales

# Get top 5 movies
curl http://localhost:8000/api/kpis/top-movies?limit=5

# Get dashboard summary
curl http://localhost:8000/api/kpis/dashboard?days=30
```

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│         Main Application (JHipster - Port 8080)              │
│                                                              │
│  When user completes ticket purchase:                       │
│  1. Save to main database                                   │
│  2. Call POST /api/sync/sale on KPI service                 │
│                                                              │
│  When displaying dashboard:                                 │
│  3. Call GET /api/kpis/* on KPI service                     │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ HTTP
                           ▼
┌─────────────────────────────────────────────────────────────┐
│      KPI Microservice (Python/FastAPI - Port 8000)          │
│                                                              │
│  POST /api/sync/sale        ──►  Store in KPI DB           │
│  GET  /api/kpis/sales       ──►  Query KPI DB              │
│  GET  /api/kpis/top-movies  ──►  Query KPI DB              │
│                                                              │
│  ┌────────────────────────────────────────────┐            │
│  │  KPI Database (PostgreSQL - Port 5433)     │            │
│  │  Separate from main DB                     │            │
│  └────────────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## 🔗 Integration Steps

### 1. Add Spring Boot Client

Copy `integration/SpringBootClient.java` to your main app:
```
src/main/java/com/cinema/integration/KpiSyncClient.java
```

### 2. Update VentaService

Add sync call after saving sales:

```java
@Service
public class VentaServiceImpl {
    @Autowired
    private KpiSyncClient kpiSyncClient;
    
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

See `integration/VentaServiceImpl.java` for complete example.

### 3. Add Angular Service

Copy `integration/angular-kpi.service.ts` to your Angular app:
```
src/main/webapp/app/services/kpi.service.ts
```

### 4. Create Dashboard Component

```typescript
export class DashboardComponent {
  constructor(private kpiService: KpiService) {}
  
  ngOnInit() {
    this.kpiService.getDashboardSummary(30).subscribe(
      data => this.dashboard = data
    );
  }
}
```

## 📚 Documentation

- **[README.md](README.md)** - Main documentation
- **[QUICKSTART.md](QUICKSTART.md)** - Detailed setup guide
- **[INTEGRATION_GUIDE.md](integration/INTEGRATION_GUIDE.md)** - Complete integration guide
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - What's included
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment

## 🧪 Test the Sync Endpoint

Try syncing a sale manually:

```bash
curl -X POST http://localhost:8000/api/sync/sale \
  -H "Content-Type: application/json" \
  -d '{
    "sale_id": 999,
    "sale_date": "2024-11-09T14:30:00",
    "total_amount": 150.00,
    "payment_method": "Tarjeta",
    "seller_id": 1,
    "customer_id": 101,
    "details": [
      {
        "detail_id": 1999,
        "screening_id": 1,
        "seat_number": "Z99",
        "unit_price": 75.00
      }
    ]
  }'
```

Then check if it appears:
```bash
curl http://localhost:8000/api/kpis/sales
```

## 📋 Available Endpoints

### Sync Endpoints (for Main App)

```
POST /api/sync/sale        # Sync completed sale ⭐ MAIN ENDPOINT
POST /api/sync/genre       # Sync genre
POST /api/sync/movie       # Sync movie
POST /api/sync/room        # Sync room
POST /api/sync/seller      # Sync seller
POST /api/sync/screening   # Sync screening
POST /api/sync/bulk        # Bulk sync
```

### KPI Endpoints (for Frontend)

```
GET /api/kpis/sales                # Sales overview
GET /api/kpis/top-movies           # Top-selling movies
GET /api/kpis/sales-by-day         # Daily trends
GET /api/kpis/revenue-by-payment   # Payment breakdown
GET /api/kpis/revenue-by-genre     # Genre breakdown
GET /api/kpis/revenue-by-room-type # Room type breakdown
GET /api/kpis/peak-hours           # Peak hours
GET /api/kpis/seller-performance   # Seller metrics
GET /api/kpis/dashboard            # Complete summary ⭐
```

## 🎨 Example Dashboard Data

```json
{
  "sales_kpis": {
    "total_sales": 150,
    "total_tickets": 300,
    "total_revenue": 15000.00,
    "average_ticket_price": 50.00
  },
  "top_movies": [
    {
      "movie_title": "Misión Imposible 8",
      "total_tickets": 500,
      "total_revenue": 25000.00
    }
  ],
  "revenue_by_payment": [
    {
      "payment_method": "Tarjeta",
      "total_revenue": 10000.00,
      "percentage": 66.67
    }
  ],
  "recent_trend": [
    {
      "period": "2024-11-09",
      "total_sales": 50,
      "total_revenue": 5000.00
    }
  ]
}
```

## 🔧 Configuration

### Main App Configuration

**application.yml:**
```yaml
kpi:
  service:
    url: http://localhost:8000
```

**environment.ts:**
```typescript
export const environment = {
  kpiServiceUrl: 'http://localhost:8000/api/kpis'
};
```

### KPI Service Configuration

Edit `.env`:
```env
DATABASE_URL=postgresql://kpi_user:kpi_password@localhost:5433/cinema_kpi_db
API_PORT=8000
CORS_ORIGINS=http://localhost:4200,http://localhost:8080
```

## 🐛 Troubleshooting

### Service won't start
```bash
docker-compose logs kpi-service
```

### Can't connect to database
```bash
docker-compose logs kpi-db
```

### CORS errors
Update `.env`:
```env
CORS_ORIGINS=http://localhost:4200,http://localhost:8080
```

## 📦 Moving to Separate Repository

```bash
# Copy to new location
cd ..
cp -r sistemacine/cinema-kpi-service ./cinema-kpi-service

# Initialize git
cd cinema-kpi-service
git init
git add .
git commit -m "Initial commit: Cinema KPI Microservice"

# Add remote and push
git remote add origin <your-repo-url>
git push -u origin main
```

## ✅ Checklist

- [ ] Service running on http://localhost:8000
- [ ] Database running on localhost:5433
- [ ] Can access http://localhost:8000/docs
- [ ] Sample data loaded (check /api/kpis/sales)
- [ ] Copied SpringBootClient.java to main app
- [ ] Copied angular-kpi.service.ts to Angular app
- [ ] Updated VentaService to sync sales
- [ ] Created dashboard component
- [ ] Tested sync endpoint
- [ ] Tested KPI endpoints

## 🎓 Next Steps

1. **Read** [INTEGRATION_GUIDE.md](integration/INTEGRATION_GUIDE.md)
2. **Integrate** with your main application
3. **Test** the sync flow
4. **Create** dashboard UI
5. **Deploy** to production (see [DEPLOYMENT.md](DEPLOYMENT.md))

## 💡 Tips

- **Async Sync**: Don't block main app waiting for KPI sync
- **Error Handling**: Log sync failures but don't fail main operations
- **Monitoring**: Track sync success/failure rates
- **Caching**: Consider Redis for frequently accessed KPIs
- **Scaling**: Service is stateless, can scale horizontally

## 📞 Need Help?

- **API Docs**: http://localhost:8000/docs
- **Integration Guide**: `integration/INTEGRATION_GUIDE.md`
- **Database Setup**: `database/README.md`
- **Deployment**: `DEPLOYMENT.md`

---

**Ready to integrate?** Start with [INTEGRATION_GUIDE.md](integration/INTEGRATION_GUIDE.md)

**Need quick setup?** See [QUICKSTART.md](QUICKSTART.md)

**Ready to deploy?** Check [DEPLOYMENT.md](DEPLOYMENT.md)
