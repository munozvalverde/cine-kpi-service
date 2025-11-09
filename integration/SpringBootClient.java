package com.cinema.integration;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

/**
 * Client for syncing data to KPI microservice from Spring Boot
 * Add this to your main application's service layer
 */
@Service
public class KpiSyncClient {

    private final WebClient webClient;

    public KpiSyncClient(
        WebClient.Builder webClientBuilder,
        @Value("${kpi.service.url:http://localhost:8000}") String kpiServiceUrl
    ) {
        this.webClient = webClientBuilder.baseUrl(kpiServiceUrl).build();
    }

    /**
     * Sync a sale to KPI service after ticket purchase
     * Call this method after successfully saving a sale in your main database
     */
    public Mono<SyncResponse> syncSale(SaleSyncDTO saleData) {
        return webClient.post()
            .uri("/api/sync/sale")
            .bodyValue(saleData)
            .retrieve()
            .bodyToMono(SyncResponse.class)
            .doOnError(error -> {
                // Log error but don't fail the main transaction
                System.err.println("Failed to sync sale to KPI service: " + error.getMessage());
            });
    }

    /**
     * Sync genre (call when creating/updating genres)
     */
    public Mono<SyncResponse> syncGenre(Long genreId, String name) {
        GenreSyncDTO dto = new GenreSyncDTO(genreId, name);
        return webClient.post()
            .uri("/api/sync/genre")
            .bodyValue(dto)
            .retrieve()
            .bodyToMono(SyncResponse.class);
    }

    /**
     * Sync movie (call when creating/updating movies)
     */
    public Mono<SyncResponse> syncMovie(MovieSyncDTO movieData) {
        return webClient.post()
            .uri("/api/sync/movie")
            .bodyValue(movieData)
            .retrieve()
            .bodyToMono(SyncResponse.class);
    }

    /**
     * Sync room (call when creating/updating rooms)
     */
    public Mono<SyncResponse> syncRoom(RoomSyncDTO roomData) {
        return webClient.post()
            .uri("/api/sync/room")
            .bodyValue(roomData)
            .retrieve()
            .bodyToMono(SyncResponse.class);
    }

    /**
     * Sync seller (call when creating/updating sellers)
     */
    public Mono<SyncResponse> syncSeller(SellerSyncDTO sellerData) {
        return webClient.post()
            .uri("/api/sync/seller")
            .bodyValue(sellerData)
            .retrieve()
            .bodyToMono(SyncResponse.class);
    }

    /**
     * Sync screening (call when creating screenings)
     */
    public Mono<SyncResponse> syncScreening(ScreeningSyncDTO screeningData) {
        return webClient.post()
            .uri("/api/sync/screening")
            .bodyValue(screeningData)
            .retrieve()
            .bodyToMono(SyncResponse.class);
    }

    /**
     * Bulk sync for initial data load
     */
    public Mono<SyncResponse> bulkSync(BulkSyncDTO bulkData) {
        return webClient.post()
            .uri("/api/sync/bulk")
            .bodyValue(bulkData)
            .retrieve()
            .bodyToMono(SyncResponse.class);
    }

    // DTOs
    public record GenreSyncDTO(Long genre_id, String name) {}

    public record MovieSyncDTO(
        Long movie_id,
        String title,
        Long genre_id,
        String genre_name,
        Integer duration,
        String status
    ) {}

    public record RoomSyncDTO(
        Long room_id,
        String name,
        String room_type,
        Integer capacity
    ) {}

    public record SellerSyncDTO(
        Long seller_id,
        String full_name,
        String email
    ) {}

    public record ScreeningSyncDTO(
        Long screening_id,
        Long movie_id,
        Long room_id,
        LocalDate screening_date,
        Instant screening_time,
        BigDecimal price
    ) {}

    public record SaleDetailSyncDTO(
        Long detail_id,
        Long screening_id,
        String seat_number,
        BigDecimal unit_price
    ) {}

    public record SaleSyncDTO(
        Long sale_id,
        Instant sale_date,
        BigDecimal total_amount,
        String payment_method,
        Long seller_id,
        Long customer_id,
        List<SaleDetailSyncDTO> details
    ) {}

    public record BulkSyncDTO(
        List<GenreSyncDTO> genres,
        List<MovieSyncDTO> movies,
        List<RoomSyncDTO> rooms,
        List<SellerSyncDTO> sellers,
        List<ScreeningSyncDTO> screenings,
        List<SaleSyncDTO> sales
    ) {}

    public record SyncResponse(
        boolean success,
        String message,
        int records_processed,
        List<String> errors
    ) {}
}
