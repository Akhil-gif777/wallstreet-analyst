"""
Simple Authentication Service (MVP)
No OAuth - just email/password with JWT tokens
"""

import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorCollection
import structlog

from app.database.mongo import get_collection
from app.database.user_models import User, UserCreate, UserPublic
from app.config import settings

logger = structlog.get_logger()

# Secret key for JWT (should be in .env in production)
SECRET_KEY = settings.secret_key if hasattr(settings, 'secret_key') else "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception as e:
        logger.error("Password verification failed", error=str(e))
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("Token expired")
        return None
    except jwt.JWTError as e:
        logger.warning("Invalid token", error=str(e))
        return None


async def create_user(user_data: UserCreate) -> User:
    """Create a new user account"""
    collection: AsyncIOMotorCollection = get_collection("users")
    
    # Check if user exists
    existing = await collection.find_one({"email": user_data.email})
    if existing:
        raise ValueError("Email already registered")
    
    # Hash password
    password_hash = hash_password(user_data.password)
    
    # Create user
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        company=user_data.company,
        password_hash=password_hash,
        plan_type="free",  # Default plan
        is_demo=False
    )
    
    # Save to database
    user_dict = user.model_dump(exclude={"id"})
    result = await collection.insert_one(user_dict)
    user_dict["id"] = str(result.inserted_id)
    
    logger.info("User created", email=user_data.email)
    
    return User(**user_dict)


async def authenticate_user(email: str, password: str) -> Optional[User]:
    """Authenticate user with email and password"""
    collection: AsyncIOMotorCollection = get_collection("users")
    
    # Find user
    user_doc = await collection.find_one({"email": email})
    if not user_doc:
        return None
    
    # Verify password
    if not verify_password(password, user_doc.get('password_hash', '')):
        return None
    
    # Update last login
    await collection.update_one(
        {"_id": user_doc["_id"]},
        {"$set": {"last_login": datetime.utcnow()}}
    )
    
    user_doc["id"] = str(user_doc["_id"])
    return User(**user_doc)


async def get_user_by_email(email: str) -> Optional[User]:
    """Get user by email"""
    collection: AsyncIOMotorCollection = get_collection("users")
    
    user_doc = await collection.find_one({"email": email})
    if not user_doc:
        return None
    
    user_doc["id"] = str(user_doc["_id"])
    return User(**user_doc)


async def get_user_by_id(user_id: str) -> Optional[User]:
    """Get user by ID"""
    from bson import ObjectId
    collection: AsyncIOMotorCollection = get_collection("users")
    
    try:
        user_doc = await collection.find_one({"_id": ObjectId(user_id)})
        if not user_doc:
            return None
        
        user_doc["id"] = str(user_doc["_id"])
        return User(**user_doc)
    except Exception as e:
        logger.error("Failed to get user by ID", error=str(e))
        return None


async def update_user_preferences(user_id: str, preferences: dict) -> bool:
    """Update user preferences"""
    from bson import ObjectId
    collection: AsyncIOMotorCollection = get_collection("users")
    
    try:
        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"preferences": preferences}}
        )
        
        return result.modified_count > 0
    except Exception as e:
        logger.error("Failed to update preferences", error=str(e))
        return False


async def create_demo_user() -> User:
    """Create or get demo user account"""
    collection: AsyncIOMotorCollection = get_collection("users")
    
    demo_email = "demo@marketanalyst.ai"
    
    # Check if demo user exists
    existing = await collection.find_one({"email": demo_email})
    if existing:
        existing["id"] = str(existing["_id"])
        return User(**existing)
    
    # Create demo user
    demo_user = User(
        email=demo_email,
        full_name="Demo User",
        company="Market Analyst AI",
        password_hash=hash_password("demo123"),  # Demo password
        plan_type="pro",  # Give demo full access
        is_demo=True
    )
    
    user_dict = demo_user.model_dump(exclude={"id"})
    result = await collection.insert_one(user_dict)
    user_dict["id"] = str(result.inserted_id)
    
    return User(**user_dict)


def user_to_public(user: User) -> UserPublic:
    """Convert User to public-safe UserPublic (no password hash)"""
    return UserPublic(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        company=user.company,
        plan_type=user.plan_type,
        preferences=user.preferences,
        created_at=user.created_at,
        last_login=user.last_login
    )

