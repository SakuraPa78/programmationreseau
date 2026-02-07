#!/bin/bash
# ============================================================================
# SCRIPT DE DÉMARRAGE - Architecture Distribuée
# ============================================================================
# Lance tous les microservices et le gateway

# Couleurs pour output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== ESMTbanqueSecure - Microservices Architecture ===${NC}\n"

# Créer un dossier pour les logs
mkdir -p logs

# Tuer les anciens processus sur les ports (optionnel)
# lsof -ti:8000,8001,8002,8003,8004 | xargs kill -9 2>/dev/null || true

# Lancer chaque service en arrière-plan

echo -e "${GREEN}[1/5] Démarrage Auth Service (port 8001)...${NC}"
python3 -m services.auth_service.main > logs/auth_service.log 2>&1 &
AUTH_PID=$!
echo "  PID: $AUTH_PID"
sleep 2

echo -e "${GREEN}[2/5] Démarrage User Service (port 8002)...${NC}"
python3 -m services.user_service.main > logs/user_service.log 2>&1 &
USER_PID=$!
echo "  PID: $USER_PID"
sleep 2

echo -e "${GREEN}[3/5] Démarrage Transaction Service (port 8003)...${NC}"
python3 -m services.transaction_service.main > logs/transaction_service.log 2>&1 &
TRANS_PID=$!
echo "  PID: $TRANS_PID"
sleep 2

echo -e "${GREEN}[4/5] Démarrage Audit Service (port 8004)...${NC}"
python3 -m services.audit_service.main > logs/audit_service.log 2>&1 &
AUDIT_PID=$!
echo "  PID: $AUDIT_PID"
sleep 2

echo -e "${GREEN}[5/5] Démarrage API Gateway (port 8000)...${NC}"
python3 -m gateway.main > logs/gateway.log 2>&1 &
GATEWAY_PID=$!
echo "  PID: $GATEWAY_PID"
sleep 2

# Sauvegarder les PIDs pour arrêt facile
echo "$AUTH_PID $USER_PID $TRANS_PID $AUDIT_PID $GATEWAY_PID" > .pids

echo -e "\n${GREEN}✅ Tous les services démarrés!${NC}\n"

echo "Services:"
echo "  🔐 Auth Service:       http://localhost:8001"
echo "  👤 User Service:       http://localhost:8002"
echo "  💳 Transaction Service: http://localhost:8003"
echo "  📋 Audit Service:      http://localhost:8004"
echo "  🚪 API Gateway:        http://localhost:8000"
echo ""
echo "Documentation:"
echo "  📚 Swagger UI:  http://localhost:8000/docs"
echo "  ❤️  Health:     http://localhost:8000/health"
echo "  ℹ️  Info:       http://localhost:8000/info"
echo ""
echo "Logs:"
echo "  tail -f logs/gateway.log"
echo "  tail -f logs/auth_service.log"
echo ""
echo "Arrêt: bash stop_services.sh"
echo ""
