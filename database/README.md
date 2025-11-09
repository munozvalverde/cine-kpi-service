## Database Setup

### 1. Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE cinema_kpi_db;

# Connect to the new database
\c cinema_kpi_db

# Run the initialization script
\i init.sql

# (Optional) Load sample data for testing
\i sample_data.sql
```

### 2. Create Read-Only User (Optional but Recommended)

```sql
-- Create user for KPI service
CREATE USER kpi_service WITH PASSWORD 'your_secure_password';

-- Grant permissions
GRANT CONNECT ON DATABASE cinema_kpi_db TO kpi_service;
GRANT USAGE ON SCHEMA public TO kpi_service;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO kpi_service;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO kpi_service;

-- For future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
    GRANT SELECT, INSERT, UPDATE ON TABLES TO kpi_service;
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
    GRANT USAGE, SELECT ON SEQUENCES TO kpi_service;
```

### 3. Update .env File

```env
DATABASE_URL=postgresql://kpi_service:your_secure_password@localhost:5432/cinema_kpi_db
```

### 4. Verify Setup

```bash
# Test connection
psql -U kpi_service -d cinema_kpi_db -c "SELECT COUNT(*) FROM kpi_genres;"
```

## Database Schema

The KPI database contains denormalized tables optimized for analytics:

- **kpi_genres** - Movie genres
- **kpi_movies** - Movies with embedded genre info
- **kpi_rooms** - Theater rooms
- **kpi_sellers** - Sales personnel
- **kpi_screenings** - Movie showings
- **kpi_sales** - Sales transactions
- **kpi_sale_details** - Individual tickets

## Indexes

The schema includes indexes on:
- Date fields (for time-based queries)
- Foreign keys (for joins)
- Payment methods (for grouping)
- Seller IDs (for performance metrics)

## Views

- **vw_sales_summary** - Pre-joined view for common queries

## Maintenance

### Backup

```bash
pg_dump -U postgres cinema_kpi_db > backup_$(date +%Y%m%d).sql
```

### Restore

```bash
psql -U postgres cinema_kpi_db < backup_20241109.sql
```

### Vacuum (Performance)

```sql
VACUUM ANALYZE;
```
