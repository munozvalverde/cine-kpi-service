from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

# Modelos de Respuesta
class SalesKPIResponse(BaseModel):
    total_sales: int = Field(description="Total number of ticket sales")
    total_tickets: int = Field(description="Total number of tickets sold")
    total_revenue: float = Field(description="Total revenue generated")
    average_ticket_price: float = Field(description="Average price per ticket")
    period_start: Optional[datetime] = Field(None, description="Start date of the period")
    period_end: Optional[datetime] = Field(None, description="End date of the period")

class TopMovieResponse(BaseModel):
    movie_id: int
    movie_title: str
    genre: Optional[str] = None
    total_tickets: int
    total_revenue: float
    average_price: float
    screenings_count: int

class SalesByPeriodResponse(BaseModel):
    period: str = Field(description="Date or period identifier")
    total_sales: int
    total_tickets: int
    total_revenue: float

class RevenueByPaymentMethodResponse(BaseModel):
    payment_method: str
    total_revenue: float
    transaction_count: int
    percentage: float

class RevenueByGenreResponse(BaseModel):
    genre_id: int
    genre_name: str
    total_revenue: float
    total_tickets: int
    movie_count: int

class RevenueByRoomTypeResponse(BaseModel):
    room_type: str
    total_revenue: float
    total_tickets: int
    average_occupancy: Optional[float] = None

class PeakHoursResponse(BaseModel):
    hour: int
    total_sales: int
    total_revenue: float

class CustomerStatsResponse(BaseModel):
    total_customers: int
    new_customers: int
    returning_customers: int
    average_tickets_per_customer: float

class SellerPerformanceResponse(BaseModel):
    seller_id: int
    seller_name: str
    total_sales: int
    total_revenue: float
    average_sale_value: float

class DashboardSummaryResponse(BaseModel):
    sales_kpis: SalesKPIResponse
    top_movies: List[TopMovieResponse]
    revenue_by_payment: List[RevenueByPaymentMethodResponse]
    recent_trend: List[SalesByPeriodResponse]

class SalesByMonthResponse(BaseModel):
    year: int
    month: int
    period: str = Field(description="Year-Month format (YYYY-MM)")
    total_sales: int
    total_tickets: int
    total_revenue: float
