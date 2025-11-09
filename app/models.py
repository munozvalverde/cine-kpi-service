from sqlalchemy import Column, BigInteger, String, Integer, Numeric, DateTime, Date, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class Genre(Base):
    __tablename__ = "kpi_genres"
    
    id = Column(BigInteger, primary_key=True, index=True)
    genre_id = Column(BigInteger, unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Movie(Base):
    __tablename__ = "kpi_movies"
    
    id = Column(BigInteger, primary_key=True, index=True)
    movie_id = Column(BigInteger, unique=True, nullable=False)
    title = Column(String(255), nullable=False)
    genre_id = Column(BigInteger, ForeignKey("kpi_genres.id"))
    genre_name = Column(String(255))
    duration = Column(Integer)
    status = Column(String(50))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Room(Base):
    __tablename__ = "kpi_rooms"
    
    id = Column(BigInteger, primary_key=True, index=True)
    room_id = Column(BigInteger, unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    room_type = Column(String(50), nullable=False)
    capacity = Column(Integer)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Seller(Base):
    __tablename__ = "kpi_sellers"
    
    id = Column(BigInteger, primary_key=True, index=True)
    seller_id = Column(BigInteger, unique=True, nullable=False)
    full_name = Column(String(500), nullable=False)
    email = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Screening(Base):
    __tablename__ = "kpi_screenings"
    
    id = Column(BigInteger, primary_key=True, index=True)
    screening_id = Column(BigInteger, unique=True, nullable=False)
    movie_id = Column(BigInteger, ForeignKey("kpi_movies.id"))
    room_id = Column(BigInteger, ForeignKey("kpi_rooms.id"))
    screening_date = Column(Date, nullable=False)
    screening_time = Column(DateTime, nullable=False)
    price = Column(Numeric(10, 2))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Sale(Base):
    __tablename__ = "kpi_sales"
    
    id = Column(BigInteger, primary_key=True, index=True)
    sale_id = Column(BigInteger, unique=True, nullable=False)
    sale_date = Column(DateTime, nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String(100), nullable=False)
    seller_id = Column(BigInteger, ForeignKey("kpi_sellers.id"))
    customer_id = Column(BigInteger)
    created_at = Column(DateTime, server_default=func.now())

class SaleDetail(Base):
    __tablename__ = "kpi_sale_details"
    
    id = Column(BigInteger, primary_key=True, index=True)
    detail_id = Column(BigInteger, unique=True, nullable=False)
    sale_id = Column(BigInteger, ForeignKey("kpi_sales.id", ondelete="CASCADE"))
    screening_id = Column(BigInteger, ForeignKey("kpi_screenings.id"))
    seat_number = Column(String(50))
    unit_price = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
