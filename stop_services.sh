#!/bin/bash
# ============================================================================
# SCRIPT D'ARRÊT - Architecture Distribuée
# ============================================================================
# Arrête tous les microservices et le gateway

echo "Arrêt des services..." 

if [ -f .pids ]; then
    read AUTH_PID USER_PID TRANS_PID AUDIT_PID GATEWAY_PID < .pids
    
    echo "Killing Auth Service (PID: $AUTH_PID)"
    kill $AUTH_PID 2>/dev/null || true
    
    echo "Killing User Service (PID: $USER_PID)"
    kill $USER_PID 2>/dev/null || true
    
    echo "Killing Transaction Service (PID: $TRANS_PID)"
    kill $TRANS_PID 2>/dev/null || true
    
    echo "Killing Audit Service (PID: $AUDIT_PID)"
    kill $AUDIT_PID 2>/dev/null || true
    
    echo "Killing Gateway (PID: $GATEWAY_PID)"
    kill $GATEWAY_PID 2>/dev/null || true
    
    rm .pids
    echo "✅ Services arrêtés"
else
    echo "Fichier .pids non trouvé. Killall Python..."
    killall python 2>/dev/null || true
fi
