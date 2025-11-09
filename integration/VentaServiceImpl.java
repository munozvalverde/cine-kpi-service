package com.cinema.service.impl;

import com.cinema.domain.Venta;
import com.cinema.domain.DetalleVenta;
import com.cinema.integration.KpiSyncClient;
import com.cinema.integration.KpiSyncClient.*;
import com.cinema.repository.VentaRepository;
import com.cinema.service.VentaService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.stream.Collectors;

/**
 * Example of how to integrate KPI sync in your VentaService
 * Add this logic to your existing VentaService implementation
 */
@Service
@Transactional
public class VentaServiceImpl implements VentaService {

    private final VentaRepository ventaRepository;
    private final KpiSyncClient kpiSyncClient;

    public VentaServiceImpl(VentaRepository ventaRepository, KpiSyncClient kpiSyncClient) {
        this.ventaRepository = ventaRepository;
        this.kpiSyncClient = kpiSyncClient;
    }

    /**
     * Save a sale and sync to KPI service
     */
    public Venta save(Venta venta) {
        // 1. Save to main database
        Venta savedVenta = ventaRepository.save(venta);

        // 2. Sync to KPI service asynchronously (non-blocking)
        syncToKpiService(savedVenta);

        return savedVenta;
    }

    /**
     * Sync sale to KPI service
     * This runs asynchronously and won't affect the main transaction
     */
    private void syncToKpiService(Venta venta) {
        try {
            // Build sale details
            List<SaleDetailSyncDTO> details = venta.getDetalles().stream()
                .map(detalle -> new SaleDetailSyncDTO(
                    detalle.getId(),
                    detalle.getFuncion().getId(),
                    detalle.getAsiento(),
                    detalle.getPrecioUnitario()
                ))
                .collect(Collectors.toList());

            // Build sale sync DTO
            SaleSyncDTO saleData = new SaleSyncDTO(
                venta.getId(),
                venta.getFecha(),
                venta.getTotal(),
                venta.getMetodoPago(),
                venta.getVendedor().getId(),
                venta.getCliente() != null ? venta.getCliente().getId() : null,
                details
            );

            // Sync asynchronously
            kpiSyncClient.syncSale(saleData)
                .subscribe(
                    response -> {
                        if (response.success()) {
                            System.out.println("Sale synced to KPI service: " + venta.getId());
                        } else {
                            System.err.println("Failed to sync sale: " + response.message());
                        }
                    },
                    error -> System.err.println("Error syncing to KPI service: " + error.getMessage())
                );
        } catch (Exception e) {
            // Log but don't fail the main transaction
            System.err.println("Exception while syncing to KPI service: " + e.getMessage());
        }
    }

    // Other service methods...
}
