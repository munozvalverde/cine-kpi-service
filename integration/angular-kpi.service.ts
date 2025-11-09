import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

/**
 * Angular service for calling KPI microservice
 * Add this to your Angular application
 */

export interface SalesKPI {
  total_sales: number;
  total_tickets: number;
  total_revenue: number;
  average_ticket_price: number;
  period_start?: string;
  period_end?: string;
}

export interface TopMovie {
  movie_id: number;
  movie_title: string;
  genre?: string;
  total_tickets: number;
  total_revenue: number;
  average_price: number;
  screenings_count: number;
}

export interface SalesByPeriod {
  period: string;
  total_sales: number;
  total_tickets: number;
  total_revenue: number;
}

export interface RevenueByPayment {
  payment_method: string;
  total_revenue: number;
  transaction_count: number;
  percentage: number;
}

export interface DashboardSummary {
  sales_kpis: SalesKPI;
  top_movies: TopMovie[];
  revenue_by_payment: RevenueByPayment[];
  recent_trend: SalesByPeriod[];
}

@Injectable({
  providedIn: 'root'
})
export class KpiService {
  private apiUrl = environment.kpiServiceUrl || 'http://localhost:8000/api/kpis';

  constructor(private http: HttpClient) {}

  /**
   * Get sales KPIs with optional date filtering
   */
  getSalesKpis(startDate?: Date, endDate?: Date): Observable<SalesKPI> {
    let params = new HttpParams();
    if (startDate) {
      params = params.set('start_date', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('end_date', endDate.toISOString());
    }
    return this.http.get<SalesKPI>(`${this.apiUrl}/sales`, { params });
  }

  /**
   * Get top-selling movies
   */
  getTopMovies(limit: number = 10, startDate?: Date, endDate?: Date): Observable<TopMovie[]> {
    let params = new HttpParams().set('limit', limit.toString());
    if (startDate) {
      params = params.set('start_date', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('end_date', endDate.toISOString());
    }
    return this.http.get<TopMovie[]>(`${this.apiUrl}/top-movies`, { params });
  }

  /**
   * Get daily sales trends
   */
  getSalesByDay(days: number = 30): Observable<SalesByPeriod[]> {
    const params = new HttpParams().set('days', days.toString());
    return this.http.get<SalesByPeriod[]>(`${this.apiUrl}/sales-by-day`, { params });
  }

  /**
   * Get revenue breakdown by payment method
   */
  getRevenueByPayment(startDate?: Date, endDate?: Date): Observable<RevenueByPayment[]> {
    let params = new HttpParams();
    if (startDate) {
      params = params.set('start_date', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('end_date', endDate.toISOString());
    }
    return this.http.get<RevenueByPayment[]>(`${this.apiUrl}/revenue-by-payment`, { params });
  }

  /**
   * Get comprehensive dashboard summary
   */
  getDashboardSummary(days: number = 30): Observable<DashboardSummary> {
    const params = new HttpParams().set('days', days.toString());
    return this.http.get<DashboardSummary>(`${this.apiUrl}/dashboard`, { params });
  }

  /**
   * Get revenue by genre
   */
  getRevenueByGenre(startDate?: Date, endDate?: Date): Observable<any[]> {
    let params = new HttpParams();
    if (startDate) {
      params = params.set('start_date', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('end_date', endDate.toISOString());
    }
    return this.http.get<any[]>(`${this.apiUrl}/revenue-by-genre`, { params });
  }

  /**
   * Get revenue by room type
   */
  getRevenueByRoomType(startDate?: Date, endDate?: Date): Observable<any[]> {
    let params = new HttpParams();
    if (startDate) {
      params = params.set('start_date', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('end_date', endDate.toISOString());
    }
    return this.http.get<any[]>(`${this.apiUrl}/revenue-by-room-type`, { params });
  }

  /**
   * Get peak hours analysis
   */
  getPeakHours(startDate?: Date, endDate?: Date): Observable<any[]> {
    let params = new HttpParams();
    if (startDate) {
      params = params.set('start_date', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('end_date', endDate.toISOString());
    }
    return this.http.get<any[]>(`${this.apiUrl}/peak-hours`, { params });
  }

  /**
   * Get seller performance metrics
   */
  getSellerPerformance(limit: number = 10, startDate?: Date, endDate?: Date): Observable<any[]> {
    let params = new HttpParams().set('limit', limit.toString());
    if (startDate) {
      params = params.set('start_date', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('end_date', endDate.toISOString());
    }
    return this.http.get<any[]>(`${this.apiUrl}/seller-performance`, { params });
  }
}
