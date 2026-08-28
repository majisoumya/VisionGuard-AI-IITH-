import logging
from pathlib import Path
from typing import Generator, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.core.config import get_settings

logger = logging.getLogger("visionguard.database")

Base = declarative_base()

# Global engine holders
_cloud_engine = None
_cloud_sessionmaker = None

_fallback_engine = None
_fallback_sessionmaker = None


def _get_fallback_engine():
    """Initializes and returns the local SQLite fallback engine."""
    global _fallback_engine, _fallback_sessionmaker
    if _fallback_engine is None:
        backend_dir = Path(__file__).resolve().parent.parent.parent
        db_path = (backend_dir / "visionguard.db").resolve()
        fallback_url = f"sqlite:///{db_path}"
        _fallback_engine = create_engine(
            fallback_url,
            connect_args={"check_same_thread": False}
        )
        _fallback_sessionmaker = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=_fallback_engine
        )
    return _fallback_engine, _fallback_sessionmaker


def _get_cloud_engine():
    """Initializes and returns the Supabase PostgreSQL cloud engine if configured."""
    global _cloud_engine, _cloud_sessionmaker
    settings = get_settings()
    db_url = settings.DATABASE_URL.strip()

    # If configured for PostgreSQL (Supabase)
    if "postgres" in db_url.lower():
        if _cloud_engine is None:
            try:
                _cloud_engine = create_engine(
                    db_url,
                    pool_pre_ping=True,
                    pool_size=10,
                    max_overflow=20,
                    connect_args={"connect_timeout": 5}
                )
                _cloud_sessionmaker = sessionmaker(
                    autocommit=False,
                    autoflush=False,
                    bind=_cloud_engine
                )
            except Exception as e:
                logger.error(f"Failed to create Supabase PostgreSQL engine: {e}")
                return None, None
        return _cloud_engine, _cloud_sessionmaker
    return None, None


# Primary engine reference
settings = get_settings()
if "postgres" in settings.DATABASE_URL.lower():
    engine, SessionLocal = _get_cloud_engine()
    if engine is None:
        engine, SessionLocal = _get_fallback_engine()
else:
    engine, SessionLocal = _get_fallback_engine()


def init_db() -> None:
    """
    Initializes database tables on startup.
    Tries Supabase Cloud first; also ensures local fallback schema is ready.
    """
    import app.models  # noqa: F401
    
    # 1. Initialize Supabase Cloud if configured
    cloud_eng, _ = _get_cloud_engine()
    if cloud_eng is not None:
        try:
            with cloud_eng.connect() as conn:
                conn.execute(text("SELECT 1"))
                Base.metadata.create_all(bind=cloud_eng)
                # Ensure heatmap_data column exists in Supabase
                conn.execute(text("ALTER TABLE analyses ADD COLUMN IF NOT EXISTS heatmap_data JSONB;"))
                conn.commit()
            logger.info("Supabase Cloud database schema initialized successfully (analyses + detected_issues + heatmap_data).")
        except Exception as e:
            logger.warning(f"Could not connect to Supabase Cloud during init_db: {e}. Fallback SQLite will be used.")

    # 2. Always ensure local fallback SQLite schema is initialized
    fb_eng, _ = _get_fallback_engine()
    try:
        Base.metadata.create_all(bind=fb_eng)
        logger.info("Local SQLite fallback schema verified.")
    except Exception as e:
        logger.error(f"Failed to initialize fallback SQLite schema: {e}")


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency providing transactional database sessions.
    Priority 1: Supabase Cloud PostgreSQL.
    Priority 2: Automatic seamless fallback to Local SQLite if Cloud has connection/network errors.
    """
    cloud_eng, cloud_sm = _get_cloud_engine()
    db = None
    
    # Try opening Supabase Cloud session
    if cloud_sm is not None:
        test_db = None
        try:
            test_db = cloud_sm()
            test_db.execute(text("SELECT 1"))
            db = test_db
        except Exception as exc:
            logger.warning(
                f"Supabase Cloud connection check failed: {exc}. Falling back to local SQLite database."
            )
            if test_db is not None:
                try:
                    test_db.close()
                except Exception:
                    pass

    # Fallback to local SQLite if cloud is not available
    if db is None:
        _, fb_sm = _get_fallback_engine()
        db = fb_sm()

    try:
        yield db
    finally:
        db.close()
