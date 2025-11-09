# Quick Start Guide

## Option 1: Local Development (Recommended for Development)

### Windows

1. **Setup**
```cmd
setup.bat
```

2. **Configure Database**
Edit `.env` file with your database credentials:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/cinema_db
```

3. **Run**
```cmd
run.bat
```

### Linux/Mac

1. **Setup**
```bash
chmod +x setup.sh run.sh
./setup.sh
```

2. **Configure Database**
Edit `.env` file with your database credentials

3. **Run**
```bash
./run.sh
```

## Option 2: Docker (Recommended for Production)

### With Docker Compose (Includes PostgreSQL)

```bash
docker-compose up -d
```

This will start:
- KPI Service on http://localhost:8000
- PostgreSQL on localhost:5432

### Docker Only (Use Existing Database)

1. **Build**
```bash
docker build -t cinema-kpi-service .
```

2. **Run**
```bash
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:password@host:5432/cinema_db \
  --name cinema-kpi \
  cinema-kpi-service
```

## Verify Installation

Open your browser:
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Test API

```bash
# Get sales KPIs
curl http://localhost:8000/api/kpis/sales

# Get top 5 movies
curl http://localhost:8000/api/kpis/top-movies?limit=5

# Get dashboard summary
curl http://localhost:8000/api/kpis/dashboard?days=30
```

## Connect from Main Application

### Update Main App Configuration

**application.yml** (Spring Boot)
```yaml
kpi:
  service:
    url: http://localhost:8000
```

**environment.ts** (Angular)
```typescript
export const environment = {
  kpiServiceUrl: 'http://localhost:8000'
};
```

## Troubleshooting

### Database Connection Error
- Verify DATABASE_URL in `.env`
- Check PostgreSQL is running
- Ensure database exists and user has permissions

### Port Already in Use
Change port in `.env`:
```env
API_PORT=8001
```

### CORS Issues
Add your frontend URL to `.env`:
```env
CORS_ORIGINS=http://localhost:4200,http://localhost:8080
```

## Next Steps

1. Review API documentation at http://localhost:8000/docs
2. Integrate with your main application
3. Add authentication if needed
4. Configure monitoring and logging
5. Deploy to production environment
