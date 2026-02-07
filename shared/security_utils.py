"""
============================================================================
UTILITAIRES DE SÉCURITÉ - ESMTbanqueSecure
============================================================================

Rate limiting et anti-replay partagés entre les services.
"""

from datetime import datetime
from fastapi import HTTPException
from slowapi import Limiter
from slowapi.util import get_remote_address

# ============================================================================
# RATE LIMITING
# ============================================================================

limiter = Limiter(key_func=get_remote_address)

# ============================================================================
# ANTI-REPLAY PROTECTION
# ============================================================================

def verify_timestamp(timestamp_header: str, max_age_seconds: int = 10) -> bool:
    """
    Vérifie qu'un timestamp n'est pas trop ancien (protection anti-rejeu)
    
    Args:
        timestamp_header: Timestamp ISO format (ex: "2026-02-04T10:30:00")
        max_age_seconds: Âge maximum autorisé en secondes (défaut: 10s)
    
    Returns:
        bool: True si timestamp valide
        
    Raises:
        HTTPException: 403 si timestamp expiré, 400 si format invalide
    """
    try:
        request_time = datetime.fromisoformat(timestamp_header)
        current_time = datetime.utcnow()
        age = (current_time - request_time).total_seconds()
        
        if age > max_age_seconds:
            raise HTTPException(
                status_code=403,
                detail=f"Timestamp de requête expiré. Âge: {age}s, Max: {max_age_seconds}s"
            )
        
        if age < -5:
            raise HTTPException(
                status_code=403,
                detail="Le timestamp de requête est dans le futur"
            )
        
        return True
        
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Format de timestamp invalide. Utilisez le format ISO (ex: 2026-02-04T10:30:00)"
        )
