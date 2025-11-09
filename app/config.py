from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Union

class Settings(BaseSettings):
    # Base de datos
    database_url: str = "postgresql://cinema:cinema@localhost:5432/cinema_db"
    
    # API
    api_title: str = "Cinema KPI Dashboard API"
    api_version: str = "1.0.0"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # CORS
    cors_origins: Union[str, list] = "http://localhost:4200,http://localhost:8080"
    
    # Caché
    cache_ttl: int = 300  # 5 minutos
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def cors_origins_list(self) -> list:
        """Convierte cors_origins a lista si es un string"""
        if isinstance(self.cors_origins, str):
            return [origin.strip() for origin in self.cors_origins.split(",")]
        return self.cors_origins

@lru_cache()
def get_settings():
    return Settings()
