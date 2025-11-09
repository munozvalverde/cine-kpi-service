from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import List, Optional
from decimal import Decimal

# Esquemas de entrada para sincronizar datos desde la aplicación principal

class GenreSyncRequest(BaseModel):
    genre_id: int
    name: str

class MovieSyncRequest(BaseModel):
    movie_id: int
    title: str
    genre_id: Optional[int] = None
    genre_name: Optional[str] = None
    duration: Optional[int] = None
    status: Optional[str] = None

class RoomSyncRequest(BaseModel):
    room_id: int
    name: str
    room_type: str
    capacity: Optional[int] = None

class SellerSyncRequest(BaseModel):
    seller_id: int
    full_name: str
    email: Optional[str] = None

class ScreeningSyncRequest(BaseModel):
    screening_id: int
    movie_id: int
    room_id: int
    screening_date: date
    screening_time: datetime
    price: Optional[Decimal] = None

class SaleDetailSyncRequest(BaseModel):
    detail_id: int
    screening_id: int
    seat_number: str
    unit_price: Decimal

class SaleSyncRequest(BaseModel):
    sale_id: int
    sale_date: datetime
    total_amount: Decimal
    payment_method: str
    seller_id: int
    customer_id: Optional[int] = None
    details: List[SaleDetailSyncRequest]

class BulkSyncRequest(BaseModel):
    """Bulk sync request for multiple entities"""
    genres: Optional[List[GenreSyncRequest]] = []
    movies: Optional[List[MovieSyncRequest]] = []
    rooms: Optional[List[RoomSyncRequest]] = []
    sellers: Optional[List[SellerSyncRequest]] = []
    screenings: Optional[List[ScreeningSyncRequest]] = []
    sales: Optional[List[SaleSyncRequest]] = []

class SyncResponse(BaseModel):
    success: bool
    message: str
    records_processed: int
    errors: Optional[List[str]] = []
