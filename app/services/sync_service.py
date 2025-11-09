from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
from app.models import Genre, Movie, Room, Seller, Screening, Sale, SaleDetail
from app.sync_schemas import (
    GenreSyncRequest, MovieSyncRequest, RoomSyncRequest, SellerSyncRequest,
    ScreeningSyncRequest, SaleSyncRequest
)

class SyncService:
    """Service for syncing data from main application to KPI database"""
    
    @staticmethod
    def sync_genre(db: Session, data: GenreSyncRequest) -> bool:
        """Sync a single genre"""
        try:
            genre = db.query(Genre).filter(Genre.genre_id == data.genre_id).first()
            if genre:
                genre.name = data.name
            else:
                genre = Genre(
                    genre_id=data.genre_id,
                    name=data.name
                )
                db.add(genre)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def sync_movie(db: Session, data: MovieSyncRequest) -> bool:
        """Sync a single movie"""
        try:
            # Get genre internal ID if genre_id is provided
            genre_internal_id = None
            if data.genre_id:
                genre = db.query(Genre).filter(Genre.genre_id == data.genre_id).first()
                if genre:
                    genre_internal_id = genre.id
            
            movie = db.query(Movie).filter(Movie.movie_id == data.movie_id).first()
            if movie:
                movie.title = data.title
                movie.genre_id = genre_internal_id
                movie.genre_name = data.genre_name
                movie.duration = data.duration
                movie.status = data.status
            else:
                movie = Movie(
                    movie_id=data.movie_id,
                    title=data.title,
                    genre_id=genre_internal_id,
                    genre_name=data.genre_name,
                    duration=data.duration,
                    status=data.status
                )
                db.add(movie)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def sync_room(db: Session, data: RoomSyncRequest) -> bool:
        """Sync a single room"""
        try:
            room = db.query(Room).filter(Room.room_id == data.room_id).first()
            if room:
                room.name = data.name
                room.room_type = data.room_type
                room.capacity = data.capacity
            else:
                room = Room(
                    room_id=data.room_id,
                    name=data.name,
                    room_type=data.room_type,
                    capacity=data.capacity
                )
                db.add(room)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def sync_seller(db: Session, data: SellerSyncRequest) -> bool:
        """Sync a single seller"""
        try:
            seller = db.query(Seller).filter(Seller.seller_id == data.seller_id).first()
            if seller:
                seller.full_name = data.full_name
                seller.email = data.email
            else:
                seller = Seller(
                    seller_id=data.seller_id,
                    full_name=data.full_name,
                    email=data.email
                )
                db.add(seller)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def sync_screening(db: Session, data: ScreeningSyncRequest) -> bool:
        """Sync a single screening"""
        try:
            # Get internal IDs
            movie = db.query(Movie).filter(Movie.movie_id == data.movie_id).first()
            room = db.query(Room).filter(Room.room_id == data.room_id).first()
            
            if not movie or not room:
                raise ValueError(f"Movie {data.movie_id} or Room {data.room_id} not found")
            
            screening = db.query(Screening).filter(
                Screening.screening_id == data.screening_id
            ).first()
            
            if screening:
                screening.movie_id = movie.id
                screening.room_id = room.id
                screening.screening_date = data.screening_date
                screening.screening_time = data.screening_time
                screening.price = data.price
            else:
                screening = Screening(
                    screening_id=data.screening_id,
                    movie_id=movie.id,
                    room_id=room.id,
                    screening_date=data.screening_date,
                    screening_time=data.screening_time,
                    price=data.price
                )
                db.add(screening)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def sync_sale(db: Session, data: SaleSyncRequest) -> bool:
        """Sync a complete sale with details"""
        try:
            # Get seller internal ID
            seller = db.query(Seller).filter(Seller.seller_id == data.seller_id).first()
            if not seller:
                raise ValueError(f"Seller {data.seller_id} not found")
            
            # Check if sale already exists
            existing_sale = db.query(Sale).filter(Sale.sale_id == data.sale_id).first()
            if existing_sale:
                # Update existing sale
                existing_sale.sale_date = data.sale_date
                existing_sale.total_amount = data.total_amount
                existing_sale.payment_method = data.payment_method
                existing_sale.seller_id = seller.id
                existing_sale.customer_id = data.customer_id
                
                # Delete old details
                db.query(SaleDetail).filter(SaleDetail.sale_id == existing_sale.id).delete()
                sale = existing_sale
            else:
                # Create new sale
                sale = Sale(
                    sale_id=data.sale_id,
                    sale_date=data.sale_date,
                    total_amount=data.total_amount,
                    payment_method=data.payment_method,
                    seller_id=seller.id,
                    customer_id=data.customer_id
                )
                db.add(sale)
                db.flush()  # Get the ID
            
            # Add sale details
            for detail_data in data.details:
                # Get screening internal ID
                screening = db.query(Screening).filter(
                    Screening.screening_id == detail_data.screening_id
                ).first()
                
                if not screening:
                    raise ValueError(f"Screening {detail_data.screening_id} not found")
                
                detail = SaleDetail(
                    detail_id=detail_data.detail_id,
                    sale_id=sale.id,
                    screening_id=screening.id,
                    seat_number=detail_data.seat_number,
                    unit_price=detail_data.unit_price
                )
                db.add(detail)
            
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
    
    @staticmethod
    def sync_genres_bulk(db: Session, genres: List[GenreSyncRequest]) -> tuple[int, List[str]]:
        """Bulk sync genres"""
        processed = 0
        errors = []
        for genre in genres:
            try:
                SyncService.sync_genre(db, genre)
                processed += 1
            except Exception as e:
                errors.append(f"Genre {genre.genre_id}: {str(e)}")
        return processed, errors
    
    @staticmethod
    def sync_movies_bulk(db: Session, movies: List[MovieSyncRequest]) -> tuple[int, List[str]]:
        """Bulk sync movies"""
        processed = 0
        errors = []
        for movie in movies:
            try:
                SyncService.sync_movie(db, movie)
                processed += 1
            except Exception as e:
                errors.append(f"Movie {movie.movie_id}: {str(e)}")
        return processed, errors
    
    @staticmethod
    def sync_rooms_bulk(db: Session, rooms: List[RoomSyncRequest]) -> tuple[int, List[str]]:
        """Bulk sync rooms"""
        processed = 0
        errors = []
        for room in rooms:
            try:
                SyncService.sync_room(db, room)
                processed += 1
            except Exception as e:
                errors.append(f"Room {room.room_id}: {str(e)}")
        return processed, errors
    
    @staticmethod
    def sync_sellers_bulk(db: Session, sellers: List[SellerSyncRequest]) -> tuple[int, List[str]]:
        """Bulk sync sellers"""
        processed = 0
        errors = []
        for seller in sellers:
            try:
                SyncService.sync_seller(db, seller)
                processed += 1
            except Exception as e:
                errors.append(f"Seller {seller.seller_id}: {str(e)}")
        return processed, errors
    
    @staticmethod
    def sync_screenings_bulk(db: Session, screenings: List[ScreeningSyncRequest]) -> tuple[int, List[str]]:
        """Bulk sync screenings"""
        processed = 0
        errors = []
        for screening in screenings:
            try:
                SyncService.sync_screening(db, screening)
                processed += 1
            except Exception as e:
                errors.append(f"Screening {screening.screening_id}: {str(e)}")
        return processed, errors
    
    @staticmethod
    def sync_sales_bulk(db: Session, sales: List[SaleSyncRequest]) -> tuple[int, List[str]]:
        """Bulk sync sales"""
        processed = 0
        errors = []
        for sale in sales:
            try:
                SyncService.sync_sale(db, sale)
                processed += 1
            except Exception as e:
                errors.append(f"Sale {sale.sale_id}: {str(e)}")
        return processed, errors

