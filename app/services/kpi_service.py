from sqlalchemy.orm import Session
from sqlalchemy import func, desc, extract, case
from datetime import datetime, timedelta
from typing import Optional, List
from app.models import Sale, SaleDetail, Screening, Movie, Genre, Room, Seller

class KPIService:
    
    @staticmethod
    def get_sales_kpis(
        db: Session, 
        start_date: Optional[datetime] = None, 
        end_date: Optional[datetime] = None
    ) -> dict:
        """Get overall sales KPIs"""
        query = db.query(
            func.count(func.distinct(Sale.id)).label('total_sales'),
            func.count(SaleDetail.id).label('total_tickets'),
            func.sum(Sale.total_amount).label('total_revenue')
        ).join(SaleDetail, SaleDetail.sale_id == Sale.id)
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        result = query.first()
        
        total_revenue = float(result.total_revenue or 0)
        total_tickets = result.total_tickets or 0
        
        return {
            'total_sales': result.total_sales or 0,
            'total_tickets': total_tickets,
            'total_revenue': total_revenue,
            'average_ticket_price': total_revenue / total_tickets if total_tickets > 0 else 0,
            'period_start': start_date,
            'period_end': end_date
        }
    
    @staticmethod
    def get_top_movies(
        db: Session, 
        limit: int = 10,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[dict]:
        """Get top-selling movies"""
        query = db.query(
            Movie.movie_id,
            Movie.title,
            Movie.genre_name.label('genre'),
            func.count(SaleDetail.id).label('total_tickets'),
            func.sum(SaleDetail.unit_price).label('total_revenue'),
            func.avg(SaleDetail.unit_price).label('average_price'),
            func.count(func.distinct(Screening.id)).label('screenings_count')
        ).join(Screening, Screening.movie_id == Movie.id)\
         .join(SaleDetail, SaleDetail.screening_id == Screening.id)\
         .join(Sale, Sale.id == SaleDetail.sale_id)
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        results = query.group_by(Movie.movie_id, Movie.title, Movie.genre_name)\
                       .order_by(desc('total_tickets'))\
                       .limit(limit)\
                       .all()
        
        return [
            {
                'movie_id': r.movie_id,
                'movie_title': r.title,
                'genre': r.genre,
                'total_tickets': r.total_tickets,
                'total_revenue': float(r.total_revenue or 0),
                'average_price': float(r.average_price or 0),
                'screenings_count': r.screenings_count
            }
            for r in results
        ]
    
    @staticmethod
    def get_sales_by_day(
        db: Session,
        days: int = 30
    ) -> List[dict]:
        """Get daily sales trends"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        results = db.query(
            func.date(Sale.sale_date).label('period'),
            func.count(func.distinct(Sale.id)).label('total_sales'),
            func.count(SaleDetail.id).label('total_tickets'),
            func.sum(Sale.total_amount).label('total_revenue')
        ).join(SaleDetail, SaleDetail.sale_id == Sale.id)\
         .filter(Sale.sale_date >= start_date)\
         .group_by(func.date(Sale.sale_date))\
         .order_by('period')\
         .all()
        
        return [
            {
                'period': str(r.period),
                'total_sales': r.total_sales,
                'total_tickets': r.total_tickets,
                'total_revenue': float(r.total_revenue or 0)
            }
            for r in results
        ]
    
    @staticmethod
    def get_revenue_by_payment_method(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[dict]:
        """Get revenue breakdown by payment method"""
        query = db.query(
            Sale.payment_method.label('payment_method'),
            func.sum(Sale.total_amount).label('total_revenue'),
            func.count(Sale.id).label('transaction_count')
        )
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        results = query.group_by(Sale.payment_method).all()
        
        total = sum(float(r.total_revenue or 0) for r in results)
        
        return [
            {
                'payment_method': r.payment_method,
                'total_revenue': float(r.total_revenue or 0),
                'transaction_count': r.transaction_count,
                'percentage': (float(r.total_revenue or 0) / total * 100) if total > 0 else 0
            }
            for r in results
        ]
    
    @staticmethod
    def get_revenue_by_genre(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[dict]:
        """Get revenue breakdown by movie genre"""
        query = db.query(
            Genre.genre_id,
            Genre.name,
            func.sum(SaleDetail.unit_price).label('total_revenue'),
            func.count(SaleDetail.id).label('total_tickets'),
            func.count(func.distinct(Movie.movie_id)).label('movie_count')
        ).join(Movie, Movie.genre_id == Genre.id)\
         .join(Screening, Screening.movie_id == Movie.id)\
         .join(SaleDetail, SaleDetail.screening_id == Screening.id)\
         .join(Sale, Sale.id == SaleDetail.sale_id)
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        results = query.group_by(Genre.genre_id, Genre.name)\
                       .order_by(desc('total_revenue'))\
                       .all()
        
        return [
            {
                'genre_id': r.genre_id,
                'genre_name': r.name,
                'total_revenue': float(r.total_revenue or 0),
                'total_tickets': r.total_tickets,
                'movie_count': r.movie_count
            }
            for r in results
        ]
    
    @staticmethod
    def get_revenue_by_room_type(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[dict]:
        """Get revenue breakdown by room type"""
        query = db.query(
            Room.room_type.label('room_type'),
            func.sum(SaleDetail.unit_price).label('total_revenue'),
            func.count(SaleDetail.id).label('total_tickets')
        ).join(Screening, Screening.room_id == Room.id)\
         .join(SaleDetail, SaleDetail.screening_id == Screening.id)\
         .join(Sale, Sale.id == SaleDetail.sale_id)
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        results = query.group_by(Room.room_type).all()
        
        return [
            {
                'room_type': r.room_type,
                'total_revenue': float(r.total_revenue or 0),
                'total_tickets': r.total_tickets,
                'average_occupancy': None  # Would need additional logic
            }
            for r in results
        ]
    
    @staticmethod
    def get_peak_hours(
        db: Session,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[dict]:
        """Get peak sales hours"""
        query = db.query(
            extract('hour', Sale.sale_date).label('hour'),
            func.count(Sale.id).label('total_sales'),
            func.sum(Sale.total_amount).label('total_revenue')
        )
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        results = query.group_by('hour')\
                       .order_by('hour')\
                       .all()
        
        return [
            {
                'hour': int(r.hour),
                'total_sales': r.total_sales,
                'total_revenue': float(r.total_revenue or 0)
            }
            for r in results
        ]
    
    @staticmethod
    def get_seller_performance(
        db: Session,
        limit: int = 10,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[dict]:
        """Get seller performance metrics"""
        query = db.query(
            Seller.seller_id,
            Seller.full_name.label('seller_name'),
            func.count(Sale.id).label('total_sales'),
            func.sum(Sale.total_amount).label('total_revenue'),
            func.avg(Sale.total_amount).label('average_sale_value')
        ).join(Sale, Sale.seller_id == Seller.id)
        
        if start_date:
            query = query.filter(Sale.sale_date >= start_date)
        if end_date:
            query = query.filter(Sale.sale_date <= end_date)
        
        results = query.group_by(Seller.seller_id, Seller.full_name)\
                       .order_by(desc('total_revenue'))\
                       .limit(limit)\
                       .all()
        
        return [
            {
                'seller_id': r.seller_id,
                'seller_name': r.seller_name,
                'total_sales': r.total_sales,
                'total_revenue': float(r.total_revenue or 0),
                'average_sale_value': float(r.average_sale_value or 0)
            }
            for r in results
        ]


    @staticmethod
    def get_sales_by_month(
        db: Session,
        months: int = 12
    ) -> List[dict]:
        """Get monthly sales comparison"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)
        
        results = db.query(
            extract('year', Sale.sale_date).label('year'),
            extract('month', Sale.sale_date).label('month'),
            func.count(func.distinct(Sale.id)).label('total_sales'),
            func.count(SaleDetail.id).label('total_tickets'),
            func.sum(Sale.total_amount).label('total_revenue')
        ).join(SaleDetail, SaleDetail.sale_id == Sale.id)\
         .filter(Sale.sale_date >= start_date)\
         .group_by('year', 'month')\
         .order_by('year', 'month')\
         .all()
        
        return [
            {
                'year': int(r.year),
                'month': int(r.month),
                'period': f"{int(r.year)}-{int(r.month):02d}",
                'total_sales': r.total_sales,
                'total_tickets': r.total_tickets,
                'total_revenue': float(r.total_revenue or 0)
            }
            for r in results
        ]
