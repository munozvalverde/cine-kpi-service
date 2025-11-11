from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List

from app.config import get_settings
from app.database import get_db
from app.services import KPIService
from app import schemas

settings = get_settings()

app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="Microservice for cinema ticket sales KPI analytics"
)

templates = Jinja2Templates(directory="app/templates")

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Dashboard visual con gráficos"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/api")
def api_root():
    """Endpoint de verificación de salud de la API"""
    return {
        "service": settings.api_title,
        "version": settings.api_version,
        "status": "healthy"
    }

@app.get("/health")
def health_check():
    """Verificación detallada de salud"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/kpis/sales", response_model=schemas.SalesKPIResponse)
def get_sales_kpis(
    start_date: Optional[datetime] = Query(None, description="Fecha de inicio para filtrar"),
    end_date: Optional[datetime] = Query(None, description="Fecha de fin para filtrar"),
    db: Session = Depends(get_db)
):
    """
    Obtiene KPIs generales de ventas incluyendo:
    - Número total de transacciones de venta
    - Total de tickets vendidos
    - Ingresos totales
    - Precio promedio por ticket
    """
    try:
        return KPIService.get_sales_kpis(db, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/top-movies", response_model=List[schemas.TopMovieResponse])
def get_top_movies(
    limit: int = Query(10, ge=1, le=50, description="Número de películas a retornar"),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Obtiene las películas más vendidas ordenadas por ventas de tickets
    """
    try:
        return KPIService.get_top_movies(db, limit, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/sales-by-day", response_model=List[schemas.SalesByPeriodResponse])
def get_sales_by_day(
    days: int = Query(30, ge=1, le=365, description="Número de días a analizar"),
    db: Session = Depends(get_db)
):
    """
    Obtiene tendencias de ventas diarias para el número especificado de días
    """
    try:
        return KPIService.get_sales_by_day(db, days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/sales-by-month", response_model=List[schemas.SalesByMonthResponse])
def get_sales_by_month(
    months: int = Query(12, ge=1, le=24, description="Número de meses a analizar"),
    db: Session = Depends(get_db)
):
    """
    Obtiene comparación de ventas mensuales para el número especificado de meses
    """
    try:
        return KPIService.get_sales_by_month(db, months)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/revenue-by-payment", response_model=List[schemas.RevenueByPaymentMethodResponse])
def get_revenue_by_payment_method(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Obtiene desglose de ingresos por método de pago
    """
    try:
        return KPIService.get_revenue_by_payment_method(db, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/revenue-by-genre", response_model=List[schemas.RevenueByGenreResponse])
def get_revenue_by_genre(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Obtiene desglose de ingresos por género de película
    """
    try:
        return KPIService.get_revenue_by_genre(db, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/revenue-by-room-type", response_model=List[schemas.RevenueByRoomTypeResponse])
def get_revenue_by_room_type(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Obtiene desglose de ingresos por tipo de sala (2D, 3D, VIP)
    """
    try:
        return KPIService.get_revenue_by_room_type(db, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/peak-hours", response_model=List[schemas.PeakHoursResponse])
def get_peak_hours(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Obtiene las horas pico de ventas durante el día
    """
    try:
        return KPIService.get_peak_hours(db, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/seller-performance", response_model=List[schemas.SellerPerformanceResponse])
def get_seller_performance(
    limit: int = Query(10, ge=1, le=50),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Obtiene métricas de rendimiento de vendedores
    """
    try:
        return KPIService.get_seller_performance(db, limit, start_date, end_date)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/kpis/dashboard", response_model=schemas.DashboardSummaryResponse)
def get_dashboard_summary(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Obtiene resumen completo del dashboard con todas las métricas clave
    """
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return {
            "sales_kpis": KPIService.get_sales_kpis(db, start_date, end_date),
            "top_movies": KPIService.get_top_movies(db, 5, start_date, end_date),
            "revenue_by_payment": KPIService.get_revenue_by_payment_method(db, start_date, end_date),
            "recent_trend": KPIService.get_sales_by_day(db, 7)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/admin/populate-db")
async def populate_database():
    """
    Endpoint administrativo para poblar la base de datos con datos de prueba.
    Genera 5000 ventas con datos realistas.
    """
    try:
        from faker import Faker
        from app.database import SessionLocal
        from app import models
        from datetime import datetime, timedelta
        import random
        
        fake = Faker('es_ES')
        db = SessionLocal()
        
        try:
            # Limpiar datos existentes
            db.query(models.SaleDetail).delete()
            db.query(models.Sale).delete()
            db.query(models.Screening).delete()
            db.query(models.Movie).delete()
            db.query(models.Genre).delete()
            db.query(models.Room).delete()
            db.query(models.Seller).delete()
            db.commit()
            
            # Crear géneros
            genre_names = ['Acción', 'Comedia', 'Drama', 'Terror', 'Ciencia Ficción', 
                           'Romance', 'Thriller', 'Aventura', 'Animación', 'Documental']
            genres = []
            for i, name in enumerate(genre_names, 1):
                genre = models.Genre(genre_id=i, name=name)
                db.add(genre)
                genres.append(genre)
            db.commit()
            
            # Crear películas
            movie_titles = [
                "Oppenheimer", "Barbie", "Guardianes de la Galaxia Vol. 3", "Spider-Man: A Través del Spider-Verso",
                "Misión Imposible", "Indiana Jones", "Los Mercenarios 4", "Transformers", "Elemental", "La Sirenita",
                "Rápidos y Furiosos X", "El Exorcista", "Insidious", "Scream VI", "Ant-Man", "Creed III", 
                "John Wick 4", "Shazam", "Dungeons & Dragons", "El Gato con Botas", "Avatar 2", "Top Gun",
                "Black Panther", "Thor", "Doctor Strange", "Jurassic World", "Minions", "Lightyear", "Elvis", "Nope",
                "Bullet Train", "La Mujer Rey", "Smile", "Halloween Ends", "Black Adam", "Terrifier 2",
                "Ticket to Paradise", "Amsterdam", "Babylon", "Los Fabelman", "Almas en Pena", "Tar", "Triángulo",
                "Todo en Todas Partes", "The Menu", "Glass Onion", "Pinocho", "Wendell & Wild", "Matilda", "Enola Holmes 2"
            ]
            movies = []
            for i, title in enumerate(movie_titles, 1):
                genre = random.choice(genres)
                movie = models.Movie(
                    movie_id=i, title=title, genre_id=genre.id, genre_name=genre.name,
                    duration=random.randint(90, 180), status='active'
                )
                db.add(movie)
                movies.append(movie)
            db.commit()
            
            # Crear salas
            room_types = ['2D', '3D', 'VIP', 'IMAX']
            rooms = []
            for i in range(1, 11):
                room = models.Room(
                    room_id=i, name=f"Sala {i}", room_type=random.choice(room_types),
                    capacity=random.randint(50, 200)
                )
                db.add(room)
                rooms.append(room)
            db.commit()
            
            # Crear vendedores
            sellers = []
            for i in range(1, 31):
                seller = models.Seller(seller_id=i, full_name=fake.name(), email=fake.email())
                db.add(seller)
                sellers.append(seller)
            db.commit()
            
            # Crear funciones
            screenings = []
            screening_id = 1
            start_date = datetime.now() - timedelta(days=120)
            for day in range(120):
                current_date = start_date + timedelta(days=day)
                for _ in range(random.randint(8, 12)):
                    screening = models.Screening(
                        screening_id=screening_id,
                        movie_id=random.choice(movies).id,
                        room_id=random.choice(rooms).id,
                        screening_date=current_date.date(),
                        screening_time=current_date.replace(hour=random.randint(10, 23), minute=random.choice([0, 15, 30, 45])),
                        price=round(random.uniform(5.0, 15.0), 2)
                    )
                    db.add(screening)
                    screenings.append(screening)
                    screening_id += 1
            db.commit()
            
            # Crear ventas
            payment_methods = ['Efectivo', 'Tarjeta', 'QR']
            sale_id = 1
            detail_id = 1
            for _ in range(5000):
                screening = random.choice(screenings)
                seller = random.choice(sellers)
                sale_date = screening.screening_time - timedelta(hours=random.randint(0, 48))
                num_tickets = random.randint(1, 6)
                total_amount = screening.price * num_tickets
                
                sale = models.Sale(
                    sale_id=sale_id, sale_date=sale_date, total_amount=total_amount,
                    payment_method=random.choice(payment_methods), seller_id=seller.id,
                    customer_id=random.randint(1, 1000)
                )
                db.add(sale)
                db.flush()
                
                for _ in range(num_tickets):
                    detail = models.SaleDetail(
                        detail_id=detail_id, sale_id=sale.id, screening_id=screening.id,
                        seat_number=f"{random.choice('ABCDEFGH')}{random.randint(1, 20)}",
                        unit_price=screening.price
                    )
                    db.add(detail)
                    detail_id += 1
                
                sale_id += 1
            
            db.commit()
            
            return {
                "success": True,
                "message": "Base de datos poblada exitosamente",
                "data": {
                    "genres": 10,
                    "movies": 50,
                    "rooms": 10,
                    "sellers": 30,
                    "screenings": len(screenings),
                    "sales": 5000
                }
            }
        finally:
            db.close()
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error poblando base de datos: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )


# ============================================
# ENDPOINTS DE SINCRONIZACIÓN DE DATOS (para llamar desde la app principal)
# ============================================

from app.services.sync_service import SyncService
from app import sync_schemas

@app.post("/api/sync/genre", response_model=sync_schemas.SyncResponse)
def sync_genre(data: sync_schemas.GenreSyncRequest, db: Session = Depends(get_db)):
    """Sincroniza un género desde la aplicación principal"""
    try:
        SyncService.sync_genre(db, data)
        return sync_schemas.SyncResponse(
            success=True,
            message="Genre synced successfully",
            records_processed=1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/movie", response_model=sync_schemas.SyncResponse)
def sync_movie(data: sync_schemas.MovieSyncRequest, db: Session = Depends(get_db)):
    """Sincroniza una película desde la aplicación principal"""
    try:
        SyncService.sync_movie(db, data)
        return sync_schemas.SyncResponse(
            success=True,
            message="Movie synced successfully",
            records_processed=1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/room", response_model=sync_schemas.SyncResponse)
def sync_room(data: sync_schemas.RoomSyncRequest, db: Session = Depends(get_db)):
    """Sincroniza una sala desde la aplicación principal"""
    try:
        SyncService.sync_room(db, data)
        return sync_schemas.SyncResponse(
            success=True,
            message="Room synced successfully",
            records_processed=1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/seller", response_model=sync_schemas.SyncResponse)
def sync_seller(data: sync_schemas.SellerSyncRequest, db: Session = Depends(get_db)):
    """Sincroniza un vendedor desde la aplicación principal"""
    try:
        SyncService.sync_seller(db, data)
        return sync_schemas.SyncResponse(
            success=True,
            message="Seller synced successfully",
            records_processed=1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/screening", response_model=sync_schemas.SyncResponse)
def sync_screening(data: sync_schemas.ScreeningSyncRequest, db: Session = Depends(get_db)):
    """Sincroniza una función desde la aplicación principal"""
    try:
        SyncService.sync_screening(db, data)
        return sync_schemas.SyncResponse(
            success=True,
            message="Screening synced successfully",
            records_processed=1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/sale", response_model=sync_schemas.SyncResponse)
def sync_sale(data: sync_schemas.SaleSyncRequest, db: Session = Depends(get_db)):
    """
    Sincroniza una venta completa con detalles desde la aplicación principal.
    Este es el endpoint principal a llamar cuando se completa una venta de tickets.
    """
    try:
        SyncService.sync_sale(db, data)
        return sync_schemas.SyncResponse(
            success=True,
            message="Sale synced successfully",
            records_processed=1
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync/bulk", response_model=sync_schemas.SyncResponse)
def sync_bulk(data: sync_schemas.BulkSyncRequest, db: Session = Depends(get_db)):
    """
    Sincronización masiva de múltiples entidades a la vez.
    Útil para carga inicial de datos o sincronización periódica.
    """
    total_processed = 0
    all_errors = []
    
    try:
        if data.genres:
            processed, errors = SyncService.sync_genres_bulk(db, data.genres)
            total_processed += processed
            all_errors.extend(errors)
        
        if data.movies:
            processed, errors = SyncService.sync_movies_bulk(db, data.movies)
            total_processed += processed
            all_errors.extend(errors)
        
        if data.rooms:
            processed, errors = SyncService.sync_rooms_bulk(db, data.rooms)
            total_processed += processed
            all_errors.extend(errors)
        
        if data.sellers:
            processed, errors = SyncService.sync_sellers_bulk(db, data.sellers)
            total_processed += processed
            all_errors.extend(errors)
        
        if data.screenings:
            processed, errors = SyncService.sync_screenings_bulk(db, data.screenings)
            total_processed += processed
            all_errors.extend(errors)
        
        if data.sales:
            processed, errors = SyncService.sync_sales_bulk(db, data.sales)
            total_processed += processed
            all_errors.extend(errors)
        
        return sync_schemas.SyncResponse(
            success=len(all_errors) == 0,
            message=f"Bulk sync completed. {total_processed} records processed.",
            records_processed=total_processed,
            errors=all_errors if all_errors else None
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
