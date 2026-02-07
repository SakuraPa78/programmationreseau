"""
============================================================================
AUTHENTIFICATION & GESTION JWT - ESMTbanqueSecure
============================================================================

Ce module gère l'authentification sécurisée des utilisateurs via:
- Hashing des mots de passe avec Bcrypt (protection contre rainbow tables)
- Génération et vérification de tokens JWT (JSON Web Tokens)

SÉCURITÉ:
- JWT permet une authentification stateless (sans session serveur)
- Bcrypt utilise un salt pour protéger contre les attaques par dictionnaire
- Les tokens ont une durée de vie limitée (expiration)
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt

# ============================================================================
# CONFIGURATION
# ============================================================================

SECRET_KEY = "ESMT_BANKING_SECURITY_DEMO_2026_SECRET_KEY_CHANGE_IN_PRODUCTION"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# ============================================================================
# HASHING DE MOTS DE PASSE
# ============================================================================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie qu'un mot de passe en clair correspond à son hash"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def get_password_hash(password: str) -> str:
    """Hash un mot de passe en clair pour le stockage sécurisé"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# ============================================================================
# GESTION DES TOKENS JWT
# ============================================================================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Crée un token JWT signé pour l'authentification"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str):
    """Décode et vérifie un token JWT"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
