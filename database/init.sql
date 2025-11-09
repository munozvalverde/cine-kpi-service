DROP TABLE IF EXISTS kpi_sale_details CASCADE;
DROP TABLE IF EXISTS kpi_sales CASCADE;
DROP TABLE IF EXISTS kpi_screenings CASCADE;
DROP TABLE IF EXISTS kpi_movies CASCADE;
DROP TABLE IF EXISTS kpi_genres CASCADE;
DROP TABLE IF EXISTS kpi_rooms CASCADE;
DROP TABLE IF EXISTS kpi_sellers CASCADE;

-- Generos
CREATE TABLE kpi_genres (
    id BIGSERIAL PRIMARY KEY,
    genre_id BIGINT NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Peliculas
CREATE TABLE kpi_movies (
    id BIGSERIAL PRIMARY KEY,
    movie_id BIGINT NOT NULL UNIQUE,
    title VARCHAR(255) NOT NULL,
    genre_id BIGINT REFERENCES kpi_genres(id),
    genre_name VARCHAR(255),
    duration INTEGER,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Salas
CREATE TABLE kpi_rooms (
    id BIGSERIAL PRIMARY KEY,
    room_id BIGINT NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    room_type VARCHAR(50) NOT NULL,
    capacity INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Vendedores
CREATE TABLE kpi_sellers (
    id BIGSERIAL PRIMARY KEY,
    seller_id BIGINT NOT NULL UNIQUE,
    full_name VARCHAR(500) NOT NULL,
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Funciones
CREATE TABLE kpi_screenings (
    id BIGSERIAL PRIMARY KEY,
    screening_id BIGINT NOT NULL UNIQUE,
    movie_id BIGINT REFERENCES kpi_movies(id),
    room_id BIGINT REFERENCES kpi_rooms(id),
    screening_date DATE NOT NULL,
    screening_time TIMESTAMP NOT NULL,
    price NUMERIC(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Ventas
CREATE TABLE kpi_sales (
    id BIGSERIAL PRIMARY KEY,
    sale_id BIGINT NOT NULL UNIQUE,
    sale_date TIMESTAMP NOT NULL,
    total_amount NUMERIC(10, 2) NOT NULL,
    payment_method VARCHAR(100) NOT NULL,
    seller_id BIGINT REFERENCES kpi_sellers(id),
    customer_id BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- DetalleVenta
CREATE TABLE kpi_sale_details (
    id BIGSERIAL PRIMARY KEY,
    detail_id BIGINT NOT NULL UNIQUE,
    sale_id BIGINT REFERENCES kpi_sales(id) ON DELETE CASCADE,
    screening_id BIGINT REFERENCES kpi_screenings(id),
    seat_number VARCHAR(50),
    unit_price NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes 
CREATE INDEX idx_sales_date ON kpi_sales(sale_date);
CREATE INDEX idx_sales_payment ON kpi_sales(payment_method);
CREATE INDEX idx_sales_seller ON kpi_sales(seller_id);
CREATE INDEX idx_details_sale ON kpi_sale_details(sale_id);
CREATE INDEX idx_details_screening ON kpi_sale_details(screening_id);
CREATE INDEX idx_screenings_movie ON kpi_screenings(movie_id);
CREATE INDEX idx_screenings_date ON kpi_screenings(screening_date);
CREATE INDEX idx_movies_genre ON kpi_movies(genre_id);

-- Create a view for common queries
CREATE OR REPLACE VIEW vw_sales_summary AS
SELECT 
    s.id,
    s.sale_id,
    s.sale_date,
    s.total_amount,
    s.payment_method,
    seller.full_name as seller_name,
    COUNT(sd.id) as ticket_count,
    m.title as movie_title,
    m.genre_name,
    r.room_type
FROM kpi_sales s
LEFT JOIN kpi_sellers seller ON s.seller_id = seller.id
LEFT JOIN kpi_sale_details sd ON sd.sale_id = s.id
LEFT JOIN kpi_screenings sc ON sd.screening_id = sc.id
LEFT JOIN kpi_movies m ON sc.movie_id = m.id
LEFT JOIN kpi_rooms r ON sc.room_id = r.id
GROUP BY s.id, s.sale_id, s.sale_date, s.total_amount, s.payment_method, 
         seller.full_name, m.title, m.genre_name, r.room_type;

-- Function to update timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_kpi_genres_updated_at BEFORE UPDATE ON kpi_genres 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_kpi_movies_updated_at BEFORE UPDATE ON kpi_movies 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_kpi_rooms_updated_at BEFORE UPDATE ON kpi_rooms 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_kpi_sellers_updated_at BEFORE UPDATE ON kpi_sellers 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_kpi_screenings_updated_at BEFORE UPDATE ON kpi_screenings 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
