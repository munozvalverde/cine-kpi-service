"""
Script to populate the KPI database with fake data using Faker
"""
from faker import Faker
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from app import models

fake = Faker('es_ES')  # Spanish locale

def create_genres(db: Session, count: int = 10):
    """Create fake genres"""
    genres = []
    genre_names = ['Acción', 'Comedia', 'Drama', 'Terror', 'Ciencia Ficción', 
                   'Romance', 'Thriller', 'Aventura', 'Animación', 'Documental']
    
    for i, name in enumerate(genre_names[:count], 1):
        genre = models.Genre(genre_id=i, name=name)
        db.add(genre)
        genres.append(genre)
    
    db.commit()
    print(f"✓ Created {count} genres")
    return genres

def create_movies(db: Session, genres: list, count: int = 50):
    """Create fake movies with real movie titles"""
    movies = []
    
    # Lista de películas reales populares
    movie_titles = [
        "Oppenheimer", "Barbie", "Guardianes de la Galaxia Vol. 3", "Spider-Man: A Través del Spider-Verso",
        "Misión Imposible: Sentencia Mortal Parte Uno", "Indiana Jones y el Dial del Destino",
        "Los Mercenarios 4", "Transformers: El Despertar de las Bestias", "Elemental", "La Sirenita",
        "Rápidos y Furiosos X", "El Exorcista del Papa", "Insidious: La Puerta Roja", "Scream VI",
        "Ant-Man y la Avispa: Quantumanía", "Creed III", "John Wick 4", "Shazam! La Furia de los Dioses",
        "Dungeons & Dragons: Honor Entre Ladrones", "El Gato con Botas: El Último Deseo", "Avatar: El Camino del Agua",
        "Top Gun: Maverick", "Black Panther: Wakanda Forever", "Thor: Amor y Trueno", "Doctor Strange en el Multiverso de la Locura",
        "Jurassic World: Dominion", "Minions: El Origen de Gru", "Lightyear", "Elvis", "Nope",
        "Bullet Train", "La Mujer Rey", "Smile", "Halloween Ends", "Black Adam", "Terrifier 2",
        "Ticket to Paradise", "Amsterdam", "Babylon", "Los Fabelman", "Almas en Pena de Inisherin",
        "Tar", "Triángulo de Tristeza", "Todo en Todas Partes al Mismo Tiempo", "The Menu",
        "Glass Onion: Un Misterio de Knives Out", "Pinocho de Guillermo del Toro", "Wendell & Wild",
        "Matilda", "Enola Holmes 2", "La Ballena", "Aftersun", "Causeway", "She Said"
    ]
    
    # Asegurar que tenemos suficientes títulos
    while len(movie_titles) < count:
        movie_titles.append(f"Película {len(movie_titles) + 1}")
    
    for i in range(1, count + 1):
        genre = random.choice(genres)
        movie = models.Movie(
            movie_id=i,
            title=movie_titles[i-1],
            genre_id=genre.id,
            genre_name=genre.name,
            duration=random.randint(90, 180),
            status='active'
        )
        db.add(movie)
        movies.append(movie)
    
    db.commit()
    print(f"✓ Created {count} movies")
    return movies

def create_rooms(db: Session, count: int = 10):
    """Create fake rooms"""
    rooms = []
    room_types = ['2D', '3D', 'VIP', 'IMAX']
    
    for i in range(1, count + 1):
        room = models.Room(
            room_id=i,
            name=f"Sala {i}",
            room_type=random.choice(room_types),
            capacity=random.randint(50, 200)
        )
        db.add(room)
        rooms.append(room)
    
    db.commit()
    print(f"✓ Created {count} rooms")
    return rooms

def create_sellers(db: Session, count: int = 20):
    """Create fake sellers"""
    sellers = []
    for i in range(1, count + 1):
        seller = models.Seller(
            seller_id=i,
            full_name=fake.name(),
            email=fake.email()
        )
        db.add(seller)
        sellers.append(seller)
    
    db.commit()
    print(f"✓ Created {count} sellers")
    return sellers

def create_screenings(db: Session, movies: list, rooms: list, days: int = 30):
    """Create fake screenings"""
    screenings = []
    screening_id = 1
    start_date = datetime.now() - timedelta(days=days)
    
    for day in range(days):
        current_date = start_date + timedelta(days=day)
        # 8-12 screenings per day (more realistic for a cinema)
        for _ in range(random.randint(8, 12)):
            hour = random.randint(10, 23)
            minute = random.choice([0, 15, 30, 45])
            screening_time = current_date.replace(hour=hour, minute=minute, second=0)
            
            screening = models.Screening(
                screening_id=screening_id,
                movie_id=random.choice(movies).id,
                room_id=random.choice(rooms).id,
                screening_date=current_date.date(),
                screening_time=screening_time,
                price=round(random.uniform(5.0, 15.0), 2)
            )
            db.add(screening)
            screenings.append(screening)
            screening_id += 1
    
    db.commit()
    print(f"✓ Created {len(screenings)} screenings")
    return screenings

def create_sales(db: Session, screenings: list, sellers: list, count: int = 500):
    """Create fake sales with details"""
    payment_methods = ['Efectivo', 'Tarjeta', 'QR']
    sale_id = 1
    detail_id = 1
    
    for _ in range(count):
        screening = random.choice(screenings)
        seller = random.choice(sellers)
        
        # Random sale date around screening time
        sale_date = screening.screening_time - timedelta(hours=random.randint(0, 48))
        
        # Number of tickets (1-6)
        num_tickets = random.randint(1, 6)
        total_amount = screening.price * num_tickets
        
        sale = models.Sale(
            sale_id=sale_id,
            sale_date=sale_date,
            total_amount=total_amount,
            payment_method=random.choice(payment_methods),
            seller_id=seller.id,
            customer_id=random.randint(1, 1000)
        )
        db.add(sale)
        db.flush()  # Get the sale.id
        
        # Create sale details
        for ticket_num in range(num_tickets):
            detail = models.SaleDetail(
                detail_id=detail_id,
                sale_id=sale.id,
                screening_id=screening.id,
                seat_number=f"{random.choice('ABCDEFGH')}{random.randint(1, 20)}",
                unit_price=screening.price
            )
            db.add(detail)
            detail_id += 1
        
        sale_id += 1
    
    db.commit()
    print(f"✓ Created {count} sales with details")

def main():
    """Main function to populate database"""
    print("Starting database population with fake data...\n")
    
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        # Clear existing data
        print("Clearing existing data...")
        db.query(models.SaleDetail).delete()
        db.query(models.Sale).delete()
        db.query(models.Screening).delete()
        db.query(models.Movie).delete()
        db.query(models.Genre).delete()
        db.query(models.Room).delete()
        db.query(models.Seller).delete()
        db.commit()
        print("✓ Cleared existing data\n")
        
        # Create data
        genres = create_genres(db, count=10)
        movies = create_movies(db, genres, count=50)
        rooms = create_rooms(db, count=10)
        sellers = create_sellers(db, count=30)
        screenings = create_screenings(db, movies, rooms, days=120)
        create_sales(db, screenings, sellers, count=5000)
        
        print("\n✅ Database populated successfully!")
        print(f"   - 10 genres")
        print(f"   - 50 movies")
        print(f"   - 10 rooms")
        print(f"   - 30 sellers")
        print(f"   - {len(screenings)} screenings (últimos 120 días)")
        print(f"   - 5000 sales")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
