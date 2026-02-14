"""
============================================================================
AUDIT MICROSERVICE - ESMTbanqueSecure
============================================================================

Service d'audit et logging distribué:
- Enregistre tous les événements sécurité
- Génère rapports d'audit
- Détecte activités suspectes

Port: 8004
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.config import *

# ============================================================================
# CONFIGURATION
# ============================================================================

app = FastAPI(
    title="Audit Service",
    description="Microservice d'audit et logging",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# IN-MEMORY AUDIT LOG
# ============================================================================

audit_logs = []

# ============================================================================
# MODÈLES
# ============================================================================

class AuditLog(BaseModel):
    action: str
    from_user: Optional[int] = None
    to_user: Optional[int] = None
    amount: Optional[float] = None
    timestamp: Optional[str] = None
    details: Optional[Dict[str, Any]] = None

# ============================================================================
# ENDPOINTS
# ============================================================================

@app.post("/log")
async def log_audit(entry: AuditLog):
    """
    Enregistre un événement d'audit.
    
    Utilisé par les autres services pour logger les événements sécurité.
    """
    try:
        log_entry = {
            "id": len(audit_logs) + 1,
            "action": entry.action,
            "from_user": entry.from_user,
            "to_user": entry.to_user,
            "amount": entry.amount,
            "timestamp": entry.timestamp or datetime.utcnow().isoformat(),
            "details": entry.details or {}
        }
        
        audit_logs.append(log_entry)
        
        return {
            "success": True,
            "log_id": log_entry["id"],
            "message": "Event logged"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to log event"
        }

@app.get("/logs")
async def get_audit_logs(limit: int = 100):
    """Récupère les logs d'audit (limités)"""
    return {
        "total": len(audit_logs),
        "logs": audit_logs[-limit:]
    }

@app.get("/logs/{user_id}")
async def get_user_audit_logs(user_id: int, limit: int = 50):
    """Récupère les logs d'un utilisateur spécifique"""
    user_logs = [
        log for log in audit_logs 
        if log.get("from_user") == user_id or log.get("user_id") == user_id
    ]
    
    return {
        "user_id": user_id,
        "total": len(user_logs),
        "logs": user_logs[-limit:]
    }

@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy", 
        "service": "audit_service",
        "total_logs": len(audit_logs)
    }

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    port = SERVICE_PORTS.get("audit_service", 8004)
    print(f"Starting Audit Service on port {port}...")
    uvicorn.run(app, host="127.0.0.1", port=port)
