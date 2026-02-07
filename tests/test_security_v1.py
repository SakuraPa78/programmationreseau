"""
============================================================================
TESTS DE SÉCURITÉ V1 - Tests "Rouge" (Preuve de Vulnérabilité)
============================================================================

OBJECTIF:
Ces tests DOIVENT RÉUSSIR pour prouver que V1 est vulnérable.
Un test qui passe = Une faille de sécurité détectée

PHILOSOPHIE:
Ces tests sont "à l'envers" : on teste que les attaques RÉUSSISSENT
pour démontrer les failles de V1.

ARCHITECTURE: Tests contre le Gateway (Architecture Distribuée)
"""

import pytest
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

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


class TestV1Vulnerabilities:
    """Tests des vulnérabilités V1"""
    
    def test_v1_bola_data_leak(self, setup_services):
        """
        Test que V1 permet d'accéder aux données d'un autre utilisateur (BOLA)
        
        SCÉNARIO:
        1. Sans authentification
        2. Accéder au profil de Rachidatou (ID: 2)
        3. DEVRAIT RÉUSSIR (faille de sécurité)
        """
        response = requests.get(f"{API_BASE}/v1/profile/2")
        
        assert response.status_code == 200, "V1 devrait permettre l'accès sans vérification"
        
        data = response.json()
        assert "iban" in data, "V1 devrait exposer l'IBAN"
        assert "SN76" in data["iban"], "V1 devrait retourner l'IBAN complet"
        assert "address" in data, "V1 devrait exposer l'adresse"
        
        print(f"[VULNÉRABILITÉ CONFIRMÉE] BOLA: Données de {data['username']} accessibles")


    def test_v1_banned_user_can_login(self, setup_services):
        """
        Test que V1 permet à un compte banni de se connecter
        
        SCÉNARIO: Compte banni (moussa) peut se connecter sur V1
        """
        response = requests.post(f"{API_BASE}/login", json={
            "username": "moussa",
            "password": "banned123"
        })
        
        # En V1, le compte banni devrait échouer aussi (car pas d'endpoint /v1/login séparé)
        # Mais le gateway routage vers auth service qui devrait rejeter
        assert response.status_code == 403, "Compte banni devrait être rejeté"


    def test_v1_no_rate_limiting(self, setup_services):
        """
        Test que V1 n'a pas (quasiment pas) de limitation de débit
        
        SCÉNARIO: Envoyer 10 requêtes rapidement
        """
        def send_request(i):
            try:
                r = requests.get(f"{API_BASE}/v1/profile/2", timeout=5)
                return r.status_code
            except:
                return 0
        
        results = []
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(send_request, i) for i in range(10)]
            results = [f.result() for f in as_completed(futures)]
        
        successful = sum(1 for r in results if r == 200)
        assert successful >= 8, f"V1 devrait accepter la plupart des requêtes, reçu {successful}/10"
        
        print(f"[VULNÉRABILITÉ CONFIRMÉE] Pas de rate limiting: {successful}/10 acceptées")


    def test_v1_transactions_bola(self, setup_services):
        """
        Test que V1 expose les transactions de n'importe quel utilisateur (BOLA)
        
        SCÉNARIO: Accéder aux transactions de Rachidatou sans auth
        """
        response = requests.get(f"{API_BASE}/v1/transactions/2")
        
        assert response.status_code == 200, "V1 devrait exposer les transactions sans auth"
        
        data = response.json()
        assert "transactions" in data, "Devrait retourner les transactions"
        assert len(data["transactions"]) > 0, "Devrait avoir des transactions"
        
        print(f"[VULNÉRABILITÉ CONFIRMÉE] Transactions accessibles sans auth")
