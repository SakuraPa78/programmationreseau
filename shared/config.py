"""
============================================================================
CONFIGURATION DISTRIBUÉE - ESMTbanqueSecure
============================================================================

Configuration commune pour tous les microservices d'une architecture distribuée.
"""

import os

# ============================================================================
# CONFIGURATION DES SERVICES
# ============================================================================

# Ports des microservices
SERVICE_PORTS = {
    "auth_service": 8001,
    "user_service": 8002,
    "transaction_service": 8003,
    "audit_service": 8004,
    "gateway": 8000
}

# URLs des microservices (pour communication inter-services)
SERVICE_URLs = {
    "auth_service": f"http://localhost:{SERVICE_PORTS['auth_service']}",
    "user_service": f"http://localhost:{SERVICE_PORTS['user_service']}",
    "transaction_service": f"http://localhost:{SERVICE_PORTS['transaction_service']}",
    "audit_service": f"http://localhost:{SERVICE_PORTS['audit_service']}"
}

# ============================================================================
# SECRETS (À EXTERNALISER EN PRODUCTION!)
# ============================================================================

SECRET_KEY = "ESMT_BANKING_SECURITY_DEMO_2026_SECRET_KEY_CHANGE_IN_PRODUCTION"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# ============================================================================
# TIMEOUTS ET LIMITES
# ============================================================================

# Timeout pour les appels inter-services
SERVICE_TIMEOUT = 30  # secondes

# Rate limiting
RATE_LIMIT_LOGIN = "5/minute"
RATE_LIMIT_TRANSFER = "5/minute"
RATE_LIMIT_DEFAULT = "100/minute"

# Anti-replay
TIMESTAMP_MAX_AGE = 10  # secondes

# ============================================================================
# LOGGING
# ============================================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
