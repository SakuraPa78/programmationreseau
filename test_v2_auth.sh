#!/bin/bash
# Script de test pour vérifierque OAuth2 fonctionne sur les endpoints V2

echo "╔════════════════════════════════════════════════════════════╗"
echo "║  TEST AUTHENTIFICATION V2 (OAuth2 + JWT)                   ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# 1. Obtenir le token
echo "1️⃣  Obtention du token OAuth2..."
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=marmoha&password=hacker123" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

if [ -z "$TOKEN" ]; then
    echo "❌ Erreur: Impossible d'obtenir le token"
    exit 1
fi

echo "✅ Token obtenu: ${TOKEN:0:50}..."
echo ""

# 2. Test /v2/profile
echo "2️⃣  Test GET /v2/profile..."
PROFILE=$(curl -s http://127.0.0.1:8000/v2/profile \
  -H "Authorization: Bearer $TOKEN")

echo "$PROFILE" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    if 'username' in d:
        print(f\"✅ SUCCESS! Username: {d.get('username')} | Balance: {d.get('balance')} €\")
    else:
        print(f\"❌ ERROR: {d}\")
except:
    print('❌ Invalid JSON response')
"
echo ""

# 3. Test /v2/transactions
echo "3️⃣  Test GET /v2/transactions..."
TRANS=$(curl -s http://127.0.0.1:8000/v2/transactions \
  -H "Authorization: Bearer $TOKEN")

echo "$TRANS" | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    if isinstance(d, list):
        print(f\"✅ SUCCESS! Nombre de transactions: {len(d)}\")
    else:
        print(f\"❌ ERROR: {d}\")
except:
    print('❌ Invalid JSON response')
"
echo ""

echo "╔════════════════════════════════════════════════════════════╗"
echo "║  TESTS TERMINÉS                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
