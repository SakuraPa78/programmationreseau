"""
============================================================================
TESTS DE SÉCURITÉ V2 - Tests "Vert" (Preuve de Protection)
============================================================================

OBJECTIF:
Ces tests DOIVENT RÉUSSIR pour prouver que V2 est sécurisé.

ARCHITECTURE: Tests contre le Gateway (Architecture Distribuée)
"""

import pytest
import requests
from datetime import datetime, timedelta

from shared.auth_utils import create_access_token

API_BASE = "http://localhost:8000"

@pytest.fixture(scope="module")
def setup_services():
    """Vérifier que les services API sont lancés"""
    try:
        response = requests.get(f"{API_BASE}/health", timeout=2)
        if response.status_code != 200:
            pytest.skip("API Gateway not accessible")
    except:
        pytest.skip("API Gateway not accessible - run: bash start_services.sh")


def get_valid_token(user_id: int, username: str) -> str:
    """Génère un token JWT valide pour les tests"""
    return create_access_token({"sub": str(user_id), "username": username})


class TestV2Security:
    """Tests des protections V2"""
    
    def test_v2_requires_authentication(self, setup_services):
        """Test que V2 refuse l'accès sans token JWT"""
        response = requests.get(f"{API_BASE}/v2/profile")
        assert response.status_code == 401
        print("[✅] V2 requires authentication")
    
    
    def test_v2_prevents_bola(self, setup_services):
        """Test que V2 empêche l'accès aux données d'autrui"""
        token = get_valid_token(3, "marmoha")
        response = requests.get(
            f"{API_BASE}/v2/profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "marmoha", "Should return Marmoha's data only"
        assert "*" in data["iban"], "IBAN should be masked"
        print("[✅] V2 prevents BOLA - user isolation works")
    
    
    def test_v2_blocks_banned_users(self, setup_services):
        """Test que V2 refuse la connexion des comptes bannis"""
        response = requests.post(f"{API_BASE}/login", json={
            "username": "moussa",
            "password": "banned123"
        })
        assert response.status_code == 403, "Banned users should be blocked"
        print("[✅] V2 blocks banned users")
    
    
    def test_v2_requires_timestamp_for_transfer(self, setup_services):
        """Test que V2 requiert un timestamp pour les transferts"""
        token = get_valid_token(1, "ibnou")
        response = requests.post(
            f"{API_BASE}/v2/transfer",
            json={"to_user_id": 2, "amount": 100},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 400, "Transfer without timestamp should fail"
        print("[✅] V2 requires X-Timestamp header")
    
    
    def test_v2_rejects_old_timestamps(self, setup_services):
        """Test que V2 rejette les timestamps expirés"""
        token = get_valid_token(2, "rachidatou")
        old_time = datetime.utcnow() - timedelta(seconds=15)
        
        response = requests.post(
            f"{API_BASE}/v2/transfer",
            json={"to_user_id": 1, "amount": 100},
            headers={
                "Authorization": f"Bearer {token}",
                "X-Timestamp": old_time.isoformat()
            }
        )
        assert response.status_code == 403, "Old timestamps should be rejected (anti-replay)"
        print("[✅] V2 rejects expired timestamps (anti-replay protection)")
    
    
    def test_v2_masks_sensitive_data(self, setup_services):
        """Test que V2 masque les données sensibles"""
        token = get_valid_token(2, "rachidatou")
        response = requests.get(
            f"{API_BASE}/v2/profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "*" in data["iban"], "IBAN should be masked"
        assert "[MASKED]" in data["address"], "Address should be masked"
        print(f"[✅] V2 masks sensitive data (IBAN={data['iban']})")
    
    
    def test_v2_rejects_invalid_token(self, setup_services):
        """Test que V2 rejette les tokens invalides"""
        response = requests.get(
            f"{API_BASE}/v2/profile",
            headers={"Authorization": "Bearer INVALID.TOKEN.HERE"}
        )
        assert response.status_code == 401
        print("[✅] V2 rejects invalid tokens")
