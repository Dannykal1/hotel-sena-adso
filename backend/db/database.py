import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

db_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(os.path.dirname(db_dir), ".env")
load_dotenv(dotenv_path=env_path)

# Si existe una variable de entorno DATABASE_URL la utiliza.
# Si no está disponible o falla, utiliza SQLite por defecto para que el servidor nunca se caiga.
DATABASE_URL = os.getenv("DATABASE_URL")
sqlite_path = os.path.join(db_dir, "hotel.db")
sqlite_url = f"sqlite:///{sqlite_path}"

if DATABASE_URL and not DATABASE_URL.startswith("sqlite"):
    try:
        test_engine = create_engine(DATABASE_URL)
        with test_engine.connect() as conn:
            pass
        engine = test_engine
        print("✅ Conectado a base de datos PostgreSQL")
    except Exception as e:
        print(f"⚠️ PostgreSQL no responde ({e}). Usando base de datos SQLite de respaldo...")
        DATABASE_URL = sqlite_url
        engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    DATABASE_URL = sqlite_url
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Alias de compatibilidad por si se escribe get_bd en lugar de get_db
get_bd = get_db