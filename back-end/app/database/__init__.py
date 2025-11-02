"""Database package for MongoDB connections and models"""

from app.database.mongo import get_database, get_collection

__all__ = ["get_database", "get_collection"]

