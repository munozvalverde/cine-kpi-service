# Deployment Guide

## Quick Start (Development)

### Option 1: Docker Compose (Recommended)

```bash
cd cinema-kpi-service
docker-compose up -d
```

This will:
- Create a separate PostgreSQL database for KPIs (port 5433)
- Initialize the database schema automatically
- Load sample data
- Start the KPI service on port 8000

Verify:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/kpis/sales
```

### Option 2: Local Development

```bash
# 1. Setup database
psql -U postgres -f database/init.sql

# 2. Setup Python environment
./setup.bat  # Windows
./setup.sh   # Linux/Mac

# 3. Configure .env
cp .env.example .env
# Edit .env with your database credentials

# 4. Run service
./run.bat    # Windows
./run.sh     # Linux/Mac
```

## Production Deployment

### 1. Environment Variables

Create `.env` file:

```env
DATABASE_URL=postgresql://kpi_user:secure_password@db-host:5432/cinema_kpi_db
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://your-domain.com,https://www.your-domain.com
```

### 2. Docker Deployment

```bash
# Build image
docker build -t cinema-kpi-service:1.0.0 .

# Run container
docker run -d \
  --name cinema-kpi \
  -p 8000:8000 \
  --env-file .env \
  cinema-kpi-service:1.0.0
```

### 3. Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cinema-kpi-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: cinema-kpi
  template:
    metadata:
      labels:
        app: cinema-kpi
    spec:
      containers:
      - name: kpi-service
        image: cinema-kpi-service:1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: kpi-db-secret
              key: url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: cinema-kpi-service
spec:
  selector:
    app: cinema-kpi
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

### 4. Database Setup (Production)

```sql
-- Create database
CREATE DATABASE cinema_kpi_db;

-- Create user
CREATE USER kpi_user WITH PASSWORD 'secure_password';

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE cinema_kpi_db TO kpi_user;

-- Connect and run schema
\c cinema_kpi_db
\i database/init.sql
```

### 5. Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name kpi.your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Monitoring

### Health Checks

```bash
# Basic health
curl http://localhost:8000/health

# Database connectivity
curl http://localhost:8000/api/kpis/sales
```

### Logs

```bash
# Docker
docker logs -f cinema-kpi-service

# Kubernetes
kubectl logs -f deployment/cinema-kpi-service
```

### Metrics

Add Prometheus metrics (optional):

```python
# requirements.txt
prometheus-fastapi-instrumentator==6.1.0

# main.py
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

## Scaling

### Horizontal Scaling

The service is stateless and can be scaled horizontally:

```bash
# Docker Compose
docker-compose up -d --scale kpi-service=3

# Kubernetes
kubectl scale deployment cinema-kpi-service --replicas=5
```

### Database Optimization

For high load:

1. **Read Replicas**: Use PostgreSQL read replicas
2. **Connection Pooling**: Already configured in SQLAlchemy
3. **Caching**: Add Redis for frequently accessed KPIs
4. **Indexes**: Already optimized in schema

## Backup & Recovery

### Database Backup

```bash
# Backup
docker exec cinema-kpi-postgres pg_dump -U kpi_user cinema_kpi_db > backup.sql

# Restore
docker exec -i cinema-kpi-postgres psql -U kpi_user cinema_kpi_db < backup.sql
```

### Automated Backups

```bash
# Cron job (daily at 2 AM)
0 2 * * * docker exec cinema-kpi-postgres pg_dump -U kpi_user cinema_kpi_db | gzip > /backups/kpi_$(date +\%Y\%m\%d).sql.gz
```

## Security

### 1. Database Security

- Use strong passwords
- Restrict network access
- Enable SSL connections
- Regular security updates

### 2. API Security

Add authentication (optional):

```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = "your-secret-api-key"
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

# Apply to endpoints
@app.get("/api/kpis/sales", dependencies=[Depends(verify_api_key)])
```

### 3. CORS Configuration

Update `.env` with allowed origins:

```env
CORS_ORIGINS=https://your-domain.com,https://www.your-domain.com
```

## Troubleshooting

### Service Won't Start

```bash
# Check logs
docker logs cinema-kpi-service

# Common issues:
# - Database connection failed: Check DATABASE_URL
# - Port already in use: Change API_PORT
# - Permission denied: Check file permissions
```

### Database Connection Issues

```bash
# Test connection
docker exec -it cinema-kpi-postgres psql -U kpi_user -d cinema_kpi_db

# Check if database exists
docker exec cinema-kpi-postgres psql -U kpi_user -l
```

### Performance Issues

```sql
-- Check slow queries
SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;

-- Analyze tables
VACUUM ANALYZE;

-- Check indexes
SELECT * FROM pg_indexes WHERE tablename LIKE 'kpi_%';
```

## Maintenance

### Update Service

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d
```

### Database Maintenance

```sql
-- Vacuum (weekly)
VACUUM ANALYZE;

-- Reindex (monthly)
REINDEX DATABASE cinema_kpi_db;

-- Check database size
SELECT pg_size_pretty(pg_database_size('cinema_kpi_db'));
```

## Cost Optimization

### Cloud Deployment

- **AWS**: ECS Fargate + RDS PostgreSQL
- **GCP**: Cloud Run + Cloud SQL
- **Azure**: Container Instances + Azure Database

### Resource Requirements

- **Minimum**: 256MB RAM, 0.25 CPU
- **Recommended**: 512MB RAM, 0.5 CPU
- **High Load**: 1GB RAM, 1 CPU

### Database Sizing

- **Small**: 10GB storage, 1 vCPU
- **Medium**: 50GB storage, 2 vCPU
- **Large**: 100GB+ storage, 4+ vCPU
