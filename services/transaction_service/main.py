"""
============================================================================
TRANSACTION MICROSERVICE - ESMTbanqueSecure
============================================================================

Service de gestion des transactions distribuées:
- Récupération historique transactions
- Transferts d'argent
- Anti-replay avec timestamp

Port: 8003
"""

from fastapi import FastAPI, HTTPException, Header, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import sys
import os
import requests
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.config import *
from shared.database import get_user_by_id, get_transactions, add_transaction, fake_users
from shared.security_utils import limiter, verify_timestamp
from shared.storage import get_user, update_user_balance, add_user_transaction, get_user_transactions

# ============================================================================
# CONFIGURATION
# ============================================================================

app = FastAPI(
    title="Transaction Service",
    description="Microservice de gestion des transactions",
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
# MODÈLES
# ============================================================================

class TransferRequest(BaseModel):
    to_user_id: int
    amount: float
    from_user_id: Optional[int] = None  # Pour V1 (vulnérabilité: pas de vérification)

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
        return None
    except:
        return None

def get_current_user(authorization: Optional[str] = Header(None)):
    """Extract and validate JWT"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    
    token = authorization.split(" ")[1]
    payload = get_current_user_from_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    user = get_user_by_id(int(user_id))
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    if not user.get("is_active", True):
        raise HTTPException(status_code=403, detail="Account is deactivated")
    
    return user

# ============================================================================
# ENDPOINTS - V1 (Insécurisé)
# ============================================================================

@app.get("/v1/transactions/{user_id}")
async def get_transactions_insecure_v1(user_id: int):
    """
    [V1 - INSECURISÉ] Récupère historique des transactions.
    
    VULNÉRABILITÉ: BOLA/IDOR
    - N'importe qui peut voir les transactions d'un autre utilisateur
    """
    # Utiliser le storage réel pour les transactions enregistrées
    transactions = get_user_transactions(user_id)
    return {
        "user_id": user_id,
        "transactions": transactions
    }

@app.post("/v1/transfer")
@limiter.limit("100/minute")  # V1 a un rate limit élevé (presque pas d'effet)
async def transfer_insecure_v1(body: TransferRequest, request: Request):
    """
    [V1 - INSECURISÉ] Effectue un transfert.
    
    VULNÉRABILITÉS:
    - Pas de vérification de timestamp (replay attacks)
    - Pas de vérification d'authentification
    - Accepte from_user_id du payload sans vérification (BOLA/IDOR)
    """
    # Pas de vérification JWT ni de timestamp
    to_user = get_user(body.to_user_id)
    if not to_user:
        raise HTTPException(status_code=404, detail="Destinataire non trouvé")
    
    # Utiliser from_user_id du payload s'il est fourni (vulnérabilité: pas de vérification!)
    # Si non fourni, utiliser user_id=1 par défaut
    from_user_id = body.from_user_id if body.from_user_id else 1
    from_user = get_user(from_user_id)
    
    if not from_user:
        raise HTTPException(status_code=404, detail="Utilisateur source non trouvé")
    
    if from_user["balance"] < body.amount:
        raise HTTPException(status_code=400, detail="Solde insuffisant")
    
    # Effectuer le transfert avec le système de stockage partagé
    update_user_balance(from_user_id, from_user["balance"] - body.amount)
    update_user_balance(body.to_user_id, to_user["balance"] + body.amount)
    
    # Enregistrer les transactions
    add_user_transaction(from_user_id, {
        "date": datetime.utcnow().isoformat(),
        "description": f"Transfer to user {body.to_user_id}",
        "amount": -body.amount
    })
    add_user_transaction(body.to_user_id, {
        "date": datetime.utcnow().isoformat(),
        "description": f"Transfer from user {from_user_id}",
        "amount": body.amount
    })
    
    # Notifier l'Audit Service
    try:
        requests.post(
            f"{SERVICE_URLs['audit_service']}/log",
            json={
                "action": "transfer",
                "from_user": from_user_id,
                "to_user": body.to_user_id,
                "amount": body.amount,
                "timestamp": datetime.utcnow().isoformat()
            },
            timeout=2
        )
    except:
        pass  # Audit est optionnel
    
    return {
        "success": True,
        "from": from_user_id,
        "to": body.to_user_id,
        "amount": body.amount,
        "message": "Transfert effectué"
    }

# ============================================================================
# ENDPOINTS - V2 (Sécurisé)
# ============================================================================

@app.get("/v2/transactions")
async def get_transactions_secure_v2(current_user: dict = Depends(get_current_user)):
    """
    [V2 - SÉCURISÉ] Récupère UNIQUEMENT les transactions de l'utilisateur connecté.
    
    PROTECTIONS:
    - JWT requis
    - Isolation des utilisateurs (pas de BOLA)
    """
    user_id = current_user["id"]
    # Utiliser le storage réel pour les transactions enregistrées
    transactions = get_user_transactions(user_id)
    
    return {
        "user_id": user_id,
        "transactions": transactions
    }

@app.post("/v2/transfer")
@limiter.limit(RATE_LIMIT_TRANSFER)
async def transfer_secure_v2(
    body: TransferRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
    x_timestamp: Optional[str] = Header(None, alias="X-Timestamp")
):
    """
    [V2 - SÉCURISÉ] Effectue un transfert avec protections complètes.
    
    PROTECTIONS:
    - JWT requis pour authentication
    - Timestamp vérifié (anti-replay dans les 10s)
    - Rate limiting (5 requêtes/minute)
    - L'utilisateur ne peut transférer que depuis son compte
    """
    # Vérifier timestamp (anti-replay)
    if not x_timestamp:
        raise HTTPException(status_code=400, detail="X-Timestamp header required")
    
    verify_timestamp(x_timestamp, max_age_seconds=TIMESTAMP_MAX_AGE)
    
    # Vérifier destinataire
    to_user = get_user(body.to_user_id)
    if not to_user:
        raise HTTPException(status_code=404, detail="Destinataire non trouvé")
    
    # L'expéditeur est l'utilisateur authentifié
    from_user_id = current_user["id"]
    from_user = get_user(from_user_id)
    
    # Vérifier solde
    if from_user["balance"] < body.amount:
        raise HTTPException(status_code=400, detail="Solde insuffisant")
    
    # Effectuer le transfert avec le système de stockage partagé
    update_user_balance(from_user_id, from_user["balance"] - body.amount)
    update_user_balance(body.to_user_id, to_user["balance"] + body.amount)
    
    # Enregistrer les transactions
    add_user_transaction(from_user_id, {
        "date": datetime.utcnow().isoformat(),
        "description": f"Secure Transfer to user {body.to_user_id}",
        "amount": -body.amount
    })
    add_user_transaction(body.to_user_id, {
        "date": datetime.utcnow().isoformat(),
        "description": f"Secure Transfer from user {from_user_id}",
        "amount": body.amount
    })
    
    # Notifier l'Audit Service
    try:
        requests.post(
            f"{SERVICE_URLs['audit_service']}/log",
            json={
                "action": "transfer",
                "from_user": from_user_id,
                "to_user": body.to_user_id,
                "amount": body.amount,
                "timestamp": datetime.utcnow().isoformat()
            },
            timeout=2
        )
    except:
        pass  # Audit est optionnel
    
    return {
        "success": True,
        "from": from_user_id,
        "to": body.to_user_id,
        "amount": body.amount,
        "message": "Transfert effectué avec sécurité"
    }

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "transaction_service"}

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    port = SERVICE_PORTS.get("transaction_service", 8003)
    print(f"Starting Transaction Service on port {port}...")
    uvicorn.run(app, host="127.0.0.1", port=port)
