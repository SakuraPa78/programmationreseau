"""
============================================================================
USER MICROSERVICE - ESMTbanqueSecure
============================================================================

Service utilisateur distribué:
- Récupération profils utilisateurs
- Gestion permissions/roles
- Masquage données sensibles (V2)

Port: 8002
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import sys
import os
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.config import *
from shared.database import get_user_by_id, get_transactions, fake_users
from shared.security_utils import limiter
from shared.storage import get_user, get_user_transactions

# ============================================================================
# CONFIGURATION
# ============================================================================

app = FastAPI(
    title="User Service",
    description="Microservice de gestion utilisateurs",
    version="1.0.0"
)

app.state.limiter = limiter

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# HELPERS
# ============================================================================

def get_current_user_from_token(token: str):
    """Valider le token auprès du Auth Service"""
    try:
        response = requests.post(
            f"{SERVICE_URLs['auth_service']}/verify",
            json={"token": token},
            timeout=SERVICE_TIMEOUT
        )
        
        if response.status_code == 200:
            return response.json()["payload"]
        else:
            return None
    except Exception as e:
        print(f"Auth Service error: {e}")
        return None

def get_current_user(authorization: Optional[str] = Header(None)):
    """Extract and validate JWT from Authorization header"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    
    token = authorization.split(" ")[1]
    payload = get_current_user_from_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    # Utiliser 'user_id' du payload au lieu de 'sub' car OAuth2 met username dans 'sub'
    user_id = payload.get("user_id") or payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    # Convertir en int si c'est une string numérique
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid user_id in token")
    
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Vérifier que le compte est actif
    if not user.get("is_active", True):
        raise HTTPException(status_code=403, detail="Account is deactivated")
    
    return user

# ============================================================================
# ENDPOINTS - V1 (Insécurisé)
# ============================================================================

@app.get("/v1/profile/{user_id}")
async def get_profile_insecure_v1(user_id: int):
    """
    [V1 - INSECURISÉ] Récupère le profil d'un utilisateur.
    
    VULNÉRABILITÉ: BOLA/IDOR
    - N'importe qui peut accéder au profil de n'importe quel utilisateur
    - Données sensibles exposées (IBAN, adresse)
    """
    user = get_user(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # 🚨 Pas de vérification d'authentification ni d'autorisation
    return {
        "id": user["id"],
        "username": user["username"],
        "role": user["role"],
        "balance": user["balance"],
        "email": user["email"],
        "address": user["address"],  # 🚨 Donnée sensible
        "iban": user["iban"],        # 🚨 TRÈS sensible
        "is_active": user["is_active"]
    }

# ============================================================================
# ENDPOINTS - V2 (Sécurisé)
# ============================================================================

@app.get("/v2/profile")
async def get_profile_secure_v2(current_user: dict = Depends(get_current_user)):
    """
    [V2 - SÉCURISÉ] Récupère le profil de l'utilisateur authentifié uniquement.
    
    PROTECTIONS:
    - JWT requis
    - Utilisateur ne peut voir que son propre profil (pas de BOLA)
    - Données sensibles masquées (IBAN partiellement, adresse cachée)
    - Inclut l'historique des transactions
    """
    user = get_user(current_user["id"])
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Masquer l'IBAN
    iban = user.get("iban", "")
    if len(iban) > 4:
        masked_iban = iban[:4] + "*" * (len(iban) - 4)
    else:
        masked_iban = "****"
    
    # Récupérer l'historique des transactions
    transactions = get_user_transactions(current_user["id"])
    
    return {
        "id": user["id"],
        "username": user["username"],
        "role": user["role"],
        "balance": user["balance"],
        "email": user["email"],
        "address": "[MASKED]",  # Caché
        "iban": masked_iban,    # Partiellement caché
        "is_active": user["is_active"],
        "transactions": transactions  # Ajouter l'historique
    }

@app.get("/v2/profile/{user_id}")
async def get_profile_by_id(user_id: int, current_user: dict = Depends(get_current_user)):
    """
    [V2 - SÉCURISÉ] Alternative: Même résultat que GET /v2/profile
    
    Le user_id dans l'URL est ignoré. Seul le JWT détermine
    quel profil est retourné.
    """
    return await get_profile_secure_v2(current_user)

@app.get("/v1/user/{user_id}")
async def get_user_data_v1(user_id: int):
    """[V1] Récupère les données basiques d'un utilisateur"""
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user["id"],
        "username": user["username"],
        "role": user["role"]
    }

@app.get("/v2/user")
async def get_user_data_v2(current_user: dict = Depends(get_current_user)):
    """[V2] Récupère les données de l'utilisateur connecté"""
    return {
        "id": current_user["id"],
        "username": current_user["username"],
        "role": current_user["role"]
    }

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "user_service"}

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    port = SERVICE_PORTS.get("user_service", 8002)
    print(f"Starting User Service on port {port}...")
    uvicorn.run(app, host="127.0.0.1", port=port)
