"""
============================================================================
AUTH MICROSERVICE - ESMTbanqueSecure
============================================================================

Service d'authentification distribué:
- Validation des identifiants
- Génération de JWT
- Vérification de tokens

Port: 8001
"""

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys
import os

# Ajouter le parent au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.config import *
from shared.database import get_user_by_username
from shared.auth_utils import verify_password, create_access_token, decode_token
from shared.security_utils import limiter

# ============================================================================
# INITIALISATION DU SERVICE
# ============================================================================

app = FastAPI(
    title="Auth Service",
    description="Microservice d'authentification JWT (OAuth2 Compliant)",
    version="1.1.0"
)

# Rate limiting
app.state.limiter = limiter

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# MODÈLES
# ============================================================================

class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenVerifyRequest(BaseModel):
    token: str

# ============================================================================
# ENDPOINTS
# ============================================================================

@app.post("/token", response_model=Token)
@limiter.limit(RATE_LIMIT_LOGIN)
async def login_for_access_token(request: Request, form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Authentifier un utilisateur et retourner un JWT token au format OAuth2.
    
    Vérifications:
    - Utilisateur existe
    - Mot de passe correct
    - Compte actif (is_active=True)
    """
    user = get_user_by_username(form_data.username)
    
    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(
            status_code=401, 
            detail="Identifiants invalides",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Vérifier que le compte est actif
    if not user.get("is_active", True):
        raise HTTPException(status_code=403, detail="Compte désactivé")
    
    # Générer JWT
    access_token = create_access_token(
        data={"sub": user["username"], "user_id": user["id"], "role": user["role"]}
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/login")
async def legacy_login(body: LoginRequest, request: Request):
    """
    [DEPRECATED] Ancien endpoint de login. Utiliser /token.
    ⚠️ VERSION V1 - VULNÉRABLE: AUCUNE protection contre brute force!
    """
    user = get_user_by_username(body.username)
    
    if not user or not verify_password(body.password, user["password"]):
        raise HTTPException(status_code=401, detail="Identifiants invalides")
    
    if not user.get("is_active", True):
        raise HTTPException(status_code=403, detail="Compte désactivé")
    
    token = create_access_token({"sub": str(user["id"]), "role": user["role"], "user_id": user["id"]})
    
    return {
        "success": True,
        "token": token,
        "username": user["username"],
        "role": user["role"],
        "user_id": user["id"]
    }

@app.post("/verify")
async def verify_token(body: TokenVerifyRequest):
    """
    Vérifier qu'un JWT token est valide.
    
    Retourne le payload du token si valide, sinon erreur 401.
    """
    payload = decode_token(body.token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")
    
    return {
        "valid": True,
        "payload": payload
    }

@app.get("/health")
async def health():
    """Health check pour le service discovery"""
    return {"status": "healthy", "service": "auth_service"}

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    port = SERVICE_PORTS.get("auth_service", 8001)
    print(f"Starting Auth Service on port {port}...")
    uvicorn.run(app, host="127.0.0.1", port=port)
