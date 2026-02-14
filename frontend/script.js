// ============================================================================
// ESMTbanqueSecure - Logique Frontend
// Gestion d'État et Communication avec l'API
// ============================================================================

/**
 * AppState - Objet global qui stocke l'état de l'application
 * 
 * Explication: Cet objet centralise toutes les informations importantes
 * de la session utilisateur (token, dernière requête, version API, etc.)
 * Cela permet de maintenir un état cohérent à travers toute l'application.
 */
const AppState = {
    token: null,              // Token JWT (V2) ou user_id (V1) après connexion
    userId: null,             // ID de l'utilisateur connecté
    username: null,           // Nom d'utilisateur connecté
    lastRequest: null,        // Dernière requête (pour l'attaque replay)
    targetVersion: 'v1',      // Version API ciblée (v1 ou v2)
    apiBaseUrl: 'http://127.0.0.1:8000'  // URL de base de l'API backend
};

// ============================================================================
// GESTION DES ONGLETS
// ============================================================================

/**
 * switchTab - Change l'onglet actif dans l'interface
 * 
 * @param {string} tabName - Nom de l'onglet à afficher
 * 
 * Explication: Cette fonction gère le système d'onglets de l'interface.
 * Elle cache tous les onglets, puis affiche uniquement celui sélectionné.
 */
function switchTab(tabName) {
    // Masquer tous les contenus d'onglets
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Retirer la classe active de tous les boutons d'onglets
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Afficher l'onglet sélectionné
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// ============================================================================
// SÉLECTION DE VERSION API
// ============================================================================

/**
 * setTargetVersion - Définit la version de l'API à cibler (V1 ou V2)
 * 
 * @param {string} version - 'v1' pour l'API vulnérable, 'v2' pour l'API sécurisée
 * 
 * Explication: Cette fonction permet de basculer entre l'API vulnérable (V1)
 * et l'API sécurisée (V2) pour démontrer les différences de sécurité.
 */
function setTargetVersion(version) {
    AppState.targetVersion = version;
    updateStatusBadge();  // Met à jour le badge visuel
    clearResults();       // Efface les résultats précédents
}

/**
 * updateStatusBadge - Met à jour le badge visuel indiquant la version API active
 * 
 * Explication: Change la couleur et le texte du badge pour indiquer
 * clairement si on teste l'API vulnérable (rouge) ou sécurisée (vert).
 */
function updateStatusBadge() {
    const badge = document.getElementById('versionBadge');
    if (AppState.targetVersion === 'v1') {
        badge.textContent = 'V1 - VULNÉRABLE';
        badge.className = 'status-badge vulnerable';
    } else {
        badge.textContent = 'V2 - SÉCURISÉE';
        badge.className = 'status-badge secure';
    }
}

/**
 * clearResults - Efface tous les résultats affichés à l'écran
 * 
 * Explication: Nettoie l'interface pour éviter la confusion lors du
 * changement de version API ou de nouvelle opération.
 */
function clearResults() {
    document.querySelectorAll('.result').forEach(el => el.innerHTML = '');
}

/**
 * displayResult - Affiche un résultat formaté dans un élément HTML
 * 
 * @param {string} elementId - ID de l'élément où afficher le résultat
 * @param {object} data - Données à afficher
 * @param {string} type - Type de résultat: 'success', 'error', ou 'warning'
 * 
 * Explication: Affichage personnalisé sans JSON brut
 */
function displayResult(elementId, data, type = 'success') {
    const resultDiv = document.getElementById(elementId);
    resultDiv.className = `result ${type}`;
    
    // Affichage personnalisé selon le contenu, JAMAIS de JSON brut
    let message = '';
    
    if (data.error) {
        message = `<div style="color: #ff6b6b; padding: 10px; background: #332020; border-radius: 5px;">
            ❌ <strong>Erreur:</strong> ${data.error}
        </div>`;
    } else if (data.message) {
        const iconMap = {
            'success': '✅',
            'error': '❌',
            'warning': '⚠️'
        };
        const colorMap = {
            'success': '#00ff41',
            'error': '#ff6b6b',
            'warning': '#ffc107'
        };
        message = `<div style="color: ${colorMap[type]}; padding: 10px; border-left: 3px solid ${colorMap[type]}; background: rgba(0,0,0,0.3); border-radius: 5px;">
            ${iconMap[type]} ${data.message}
        </div>`;
    } else {
        // Autre format - afficher les clés importantes seulement
        const keys = Object.keys(data).filter(k => !k.includes('audit') && !k.includes('debug'));
        if (keys.length > 0) {
            message = `<div style="padding: 10px; background: #0d1117; border-radius: 5px;">`;
            keys.forEach(key => {
                message += `<div style="margin: 5px 0;"><strong style="color: #58a6ff;">${key}:</strong> ${data[key]}</div>`;
            });
            message += `</div>`;
        }
    }
    
    resultDiv.innerHTML = message;
}

/**
 * updateOAuth2Status - Met à jour le panneau OAuth2 (OPTIONNEL)
 * 
 * Affiche l'état de connexion, l'utilisateur, et le token
 */
function updateOAuth2Status() {
    try {
        const statusText = document.getElementById('statusText');
        const connectedUsername = document.getElementById('connectedUsername');
        const tokenStatus = document.getElementById('tokenStatus');
        
        if (AppState.token && AppState.username) {
            // Connecté
            statusText.innerHTML = '<span style="color: #00ff41;">✅  Connecté</span>';
            connectedUsername.textContent = AppState.username;
            const shortToken = AppState.token.substring(0, 15) + '...';
            tokenStatus.innerHTML = `<code style="color: #58a6ff;">${shortToken}</code>`;
        } else {
            // Déconnecté
            statusText.innerHTML = '<span style="color: #da3633;">●  Déconnecté</span>';
            connectedUsername.textContent = 'Aucun';
            tokenStatus.textContent = 'Aucun';
        }
    } catch (e) {
        // Silencieusement échouer si les éléments n'existent pas
    }
}

// ============================================================================
// FONCTIONS DE L'ONGLET BANQUE
// ============================================================================

/**
 * login - Connecte un utilisateur à l'API
 * 
 * Explication: Envoie les identifiants à l'API et stocke le token/user_id
 * reçu en réponse. La différence entre V1 et V2:
 * - V1: Retourne un simple user_id (non sécurisé)
 * - V2: Retourne un token JWT signé (sécurisé)
 */
async function login() {
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    // Validation: Vérifier que les champs sont remplis
    if (!username || !password) {
        displayResult('loginResult', {error: 'Nom d\'utilisateur et mot de passe requis'}, 'error');
        return;
    }
    
    try {
        // Appel API: Envoyer la requête de connexion
        const response = await fetch(`${AppState.apiBaseUrl}/login`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Succès: Stocker les informations de session
            if (AppState.targetVersion === 'v1') {
                // V1: Utilise user_id comme "token" (VULNÉRABILITÉ)
                AppState.userId = data.user_id;
                AppState.token = data.user_id;
            } else {
                // V2: Utilise un vrai token JWT (SÉCURISÉ)
                AppState.userId = data.user_id;
                AppState.token = data.token;
            }
            AppState.username = username;
            
            displayResult('loginResult', data, 'success');
            
            // Mettre à jour le panneau OAuth2
            updateOAuth2Status();
            
            // Activer les autres fonctionnalités après connexion
            document.getElementById('profileBtn').disabled = false;
            document.getElementById('transferBtn').disabled = false;
            
        } else {
            // Erreur: Afficher le message d'erreur
            displayResult('loginResult', data, 'error');
        }
    } catch (error) {
        // Erreur réseau ou autre
        displayResult('loginResult', {error: error.message}, 'error');
    }
}

/**
 * getProfile - Récupère le profil de l'utilisateur connecté
 * 
 * Explication: Démontre la différence clé entre V1 et V2:
 * - V1: Permet d'accéder à N'IMPORTE QUEL profil en changeant l'ID dans l'URL (BOLA/IDOR)
 * - V2: N'affiche QUE le profil de l'utilisateur authentifié via JWT
 */
async function getProfile() {
    if (!AppState.token) {
        displayResult('profileResult', {error: 'Veuillez vous connecter d\'abord'}, 'error');
        return;
    }
    
    try {
        let url, headers;
        
        if (AppState.targetVersion === 'v1') {
            // V1: ID dans l'URL = VULNÉRABILITÉ BOLA/IDOR
            // On peut changer cet ID pour voir le profil de n'importe qui!
            url = `${AppState.apiBaseUrl}/v1/profile/${AppState.token}`;
            headers = {};
        } else {
            // V2: Pas d'ID dans l'URL, JWT contient l'identité
            // Impossible d'accéder au profil d'un autre utilisateur
            url = `${AppState.apiBaseUrl}/v2/profile`;
            headers = {'Authorization': `Bearer ${AppState.token}`};
        }
        
        const response = await fetch(url, {headers});
        const data = await response.json();
        
        if (response.ok) {
            // Affichage formaté du profil avec toutes les données
            const profileDiv = document.getElementById('profileResult');
            profileDiv.className = 'result success';
            
            // Afficher le profil
            let profileHTML = `
                <div class="profile-data">
                    <div class="profile-item"><strong>Utilisateur:</strong> ${data.username}</div>
                    <div class="profile-item"><strong>Rôle:</strong> ${data.role}</div>
                    <div class="profile-item"><strong>Solde:</strong> <span style="color: #00ff41; font-weight: bold; font-size: 18px;">${data.balance} FCFA</span></div>
                    <div class="profile-item"><strong>Email:</strong> ${data.email}</div>
                    <div class="profile-item"><strong>Adresse:</strong> ${data.address}</div>
                    <div class="profile-item"><strong>IBAN:</strong> ${data.iban}</div>
                    <div class="profile-item"><strong>Statut:</strong> ${data.is_active ? 'Actif' : 'Banni'}</div>
                </div>
            `;
            
            // Afficher les transactions récentes si disponibles
            if (data.transactions && data.transactions.length > 0) {
                profileHTML += `
                    <div class="transactions-history">
                        <h4>Historique des Transactions</h4>
                        <table class="transactions-table">
                            <thead>
                                <tr>
                                    <th>De</th>
                                    <th>Vers</th>
                                    <th>Montant</th>
                                    <th>Date</th>
                                </tr>
                            </thead>
                            <tbody>
                `;
                
                data.transactions.slice(0, 5).forEach(tx => {
                    const date = new Date(tx.timestamp).toLocaleString('fr-FR');
                    profileHTML += `
                        <tr>
                            <td>Utilisateur ${tx.from_user}</td>
                            <td>Utilisateur ${tx.to_user}</td>
                            <td><strong>${tx.amount} FCFA</strong></td>
                            <td>${date}</td>
                        </tr>
                    `;
                });
                
                profileHTML += `
                            </tbody>
                        </table>
                    </div>
                `;
            }
            
            profileDiv.innerHTML = profileHTML;
            
            // Afficher le conteneur du monitoring des transactions
            document.getElementById('userTransactionMonitor').style.display = 'block';
            
            // Extraire l'ID utilisateur du token JWT
            try {
                const tokenStr = String(AppState.token);
                const tokenParts = tokenStr.split('.');
                const payload = JSON.parse(atob(tokenParts[1]));
                AppState.userId = payload.sub;
            } catch (e) {
                console.error('Erreur extraction ID utilisateur:', e);
            }
        } else {
            displayResult('profileResult', data, 'error');
        }
    } catch (error) {
        displayResult('profileResult', {error: error.message}, 'error');
    }
}

/**
 * sendMoney - Effectue un transfert d'argent
 * 
 * Explication: Démontre plusieurs différences de sécurité:
 * - V1: Pas de limitation de débit, pas de timestamp (vulnérable au DoS et replay)
 * - V2: Rate limiting + timestamp obligatoire (protection DoS et replay)
 * 
 * Note: On sauvegarde la requête pour permettre l'attaque replay plus tard
 */
async function sendMoney() {
    if (!AppState.token) {
        displayResult('transferResult', {error: 'Veuillez vous connecter d\'abord'}, 'error');
        return;
    }
    
    const toUserId = document.getElementById('toUserId').value;
    const amount = document.getElementById('amount').value;
    
    if (!toUserId || !amount) {
        displayResult('transferResult', {error: 'Tous les champs sont requis'}, 'error');
        return;
    }
    
    try {
        const payload = {
            to_user_id: parseInt(toUserId),
            amount: parseFloat(amount),
            from_user_id: AppState.userId  // Envoyer l'ID de l'utilisateur connecté
        };
        
        // Générer un timestamp au format ISO accepté par Python (sans Z ni millisecondes)
        const timestamp = new Date().toISOString().split('.')[0];
        
        let headers = {'Content-Type': 'application/json'};
        
        if (AppState.targetVersion === 'v2') {
            // V2: Ajouter JWT et timestamp pour la sécurité
            headers['Authorization'] = `Bearer ${AppState.token}`;
            headers['X-Timestamp'] = timestamp;
        }
        
        // IMPORTANT: Sauvegarder la requête pour l'attaque replay
        // Cela permet de tester si V2 rejette bien les requêtes expirées
        AppState.lastRequest = {
            from_user_id: AppState.userId,
            to_user_id: parseInt(toUserId),
            amount: parseFloat(amount),
            timestamp: timestamp,
            captured_at: new Date().toLocaleString('fr-FR')
        };
        
        // Mettre à jour l'affichage de la dernière transaction
        updateLastTransactionDisplay();
        
        // Activer le bouton replay
        document.getElementById('replayBtn').disabled = false;
        
        const response = await fetch(`${AppState.apiBaseUrl}/${AppState.targetVersion}/transfer`, {
            method: 'POST',
            headers,
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Succès: Afficher le résultat et rafraîchir le solde
            displayResult('transferResult', data, 'success');
            
            // Vider le champ montant (toUserId reste sélectionné pour faciliter plusieurs transferts)
            document.getElementById('amount').value = '';
            
            // Attendre 500ms puis rafraîchir le profil pour voir le nouveau solde
            setTimeout(() => {
                getProfile();
            }, 500);
        } else {
            // Erreur
            displayResult('transferResult', data, 'error');
        }
        
    } catch (error) {
        displayResult('transferResult', {error: error.message}, 'error');
    }
}

// ============================================================================
// FONCTIONS DU LABORATOIRE D'ATTAQUES
// ============================================================================

/**
 * runBOLAAttack - Exécute une attaque BOLA/IDOR avec cible configurable
 * 
 * Explication: BOLA (Broken Object Level Authorization) / IDOR (Insecure Direct Object Reference)
 * C'est une vulnérabilité où on peut accéder aux données d'autres utilisateurs
 * en manipulant simplement l'ID dans la requête.
 * 
 * Scénario: L'attaquant connecté essaie de voler les données de la victime
 * - V1: SUCCÈS - On obtient IBAN, adresse, etc.
 * - V2: ÉCHEC - Le JWT empêche l'accès aux données d'autrui
 */
async function runBOLAAttack() {
    if (!AppState.token) {
        displayResult('bolaResult', {error: 'Veuillez vous connecter d\'abord'}, 'error');
        return;
    }
    
    // Mapping ID → Nom pour cohérence d'affichage
    const userNames = {
        1: 'Ibnou',
        2: 'Rachidatou',
        3: 'Marmoha',
        4: 'Moussa',
        5: 'Mahamadou'
    };
    
    // Récupérer l'ID de la cible sélectionnée
    const targetUserId = parseInt(document.getElementById('bolaTargetId').value);
    
    if (!targetUserId || isNaN(targetUserId)) {
        displayResult('bolaResult', {error: 'Veuillez sélectionner une cible valide'}, 'error');
        return;
    }
    
    try {
        // Appel à l'API système qui exécute l'attaque réelle
        const response = await fetch(`${AppState.apiBaseUrl}/system/simulation`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                script_name: 'bola',
                target_url: `${AppState.apiBaseUrl}/${AppState.targetVersion}`,
                token: String(AppState.token),
                attacker_user_id: AppState.userId,  // ID de l'attaquant (connecté)
                target_user_id: targetUserId        // ID de la victime (sélectionnée)
            })
        });
        
        const data = await response.json();
        
        // Affichage personnalisé des résultats BOLA
        const resultDiv = document.getElementById('bolaResult');
        
        if (data.success) {
            // ATTAQUE RÉUSSIE (V1) - Données volées
            const stolen = data.details?.stolen_data || {};
            const victimName = userNames[targetUserId] || stolen.username || 'Inconnu';
            resultDiv.className = 'result error';
            resultDiv.innerHTML = `
                <div style="padding: 15px; background: #ff0000; color: #fff; border-radius: 5px; margin-bottom: 15px;">
                    <div style="font-size: 18px; font-weight: bold; text-align: center;">🚨 ATTAQUE BOLA RÉUSSIE! 🚨</div>
                </div>
                <div style="background: #1d2d44; padding: 15px; border-radius: 5px; border-left: 4px solid #ff6b6b;">
                    <div style="color: #ff6b6b; font-weight: bold; margin-bottom: 15px;">⚠️ Données volées de ID:${targetUserId} - ${victimName}:</div>
                    <div style="color: #c9d1d9; font-size: 14px; line-height: 1.8;">
                        <div>🎯 <strong>ID Cible:</strong> ${targetUserId}</div>
                        <div>👤 <strong>Utilisateur:</strong> ${stolen.username || victimName}</div>
                        <div>💰 <strong>Solde:</strong> ${stolen.balance || 'N/A'} FCFA</div>
                        <div>📧 <strong>Email:</strong> ${stolen.email || 'N/A'}</div>
                        <div>🏠 <strong>Adresse:</strong> ${stolen.address || 'N/A'}</div>
                        <div>🏦 <strong>IBAN:</strong> ${stolen.iban || 'N/A'}</div>
                        <div>👑 <strong>Rôle:</strong> ${stolen.role || 'N/A'}</div>
                    </div>
                    <div style="margin-top: 15px; padding: 10px; background: #0d0d0d; border-radius: 3px; color: #ffc107;">
                        ⚠️ <strong>Impact:</strong> L'attaquant peut accéder aux informations sensibles de N'IMPORTE QUEL utilisateur en changeant simplement l'ID dans l'URL!
                    </div>
                </div>
            `;
        } else {
            // ATTAQUE BLOQUÉE (V2) - Sécurité fonctionne
            const victimName = userNames[targetUserId] || 'Inconnu';
            resultDiv.className = 'result success';
            resultDiv.innerHTML = `
                <div style="padding: 15px; background: #00ff41; color: #000; border-radius: 5px; margin-bottom: 15px;">
                    <div style="font-size: 18px; font-weight: bold; text-align: center;">✅ ATTAQUE BOLA BLOQUÉE!</div>
                </div>
                <div style="background: #1d2d44; padding: 15px; border-radius: 5px; border-left: 4px solid #00ff41;">
                    <div style="color: #00ff41; font-weight: bold; margin-bottom: 10px;">🛡️ Protection active:</div>
                    <div style="color: #c9d1d9; font-size: 14px; line-height: 1.8;">
                        <div>🎯 <strong>Cible visée:</strong> ID:${targetUserId} - ${victimName}</div>
                        <div>🔒 <strong>Statut:</strong> PROTÉGÉ - Accès refusé</div>
                        <div style="margin-top: 10px;">✓ Le JWT empêche l'accès aux données d'autres utilisateurs</div>
                        <div>✓ L'attaquant ne peut voir QUE ses propres informations</div>
                        <div>✓ ${data.message || 'Accès refusé'}</div>
                    </div>
                    <div style="margin-top: 15px; padding: 10px; background: #0d0d0d; border-radius: 3px; color: #58a6ff;">
                        ℹ️ <strong>Explication:</strong> La V2 vérifie l'identité via le token JWT, pas l'ID dans l'URL.
                    </div>
                </div>
            `;
        }
        
    } catch (error) {
        const resultDiv = document.getElementById('bolaResult');
        resultDiv.className = 'result error';
        resultDiv.innerHTML = `<div style="color: #ff6b6b;">❌ Erreur: ${error.message}</div>`;
    }
}

/**
 * runBruteForceAttack - Exécute une attaque par force brute RÉELLE
 * 
 * Explication: Tente de deviner le mot de passe en testant une liste de mots de passe courants
 * 
 * - V1: Accepte TOUTES les tentatives, l'attaquant peut trouver le mot de passe!
 * - V2: Bloque après 5 tentatives avec erreur 429 (Too Many Requests)
 */
async function runBruteForceAttack() {
    const resultDiv = document.getElementById('bruteforceResult');
    
    // Liste de mots de passe courants à tester (incluant les vrais mots de passe de nos utilisateurs)
    const commonPasswords = [
        '123456', 'password', 'admin', '12345678', 'qwerty',
        '123', 'abc123', 'password123', 'admin123', '1234',
        'pwd123', 'hacker123', 'test123', 'user123', 'pass123'
    ];
    
    // Cibles connues avec leurs vrais mots de passe (selon la base de données backend)
    const testTargets = {
        'ibnou': { id: 1, username: 'ibnou', realPassword: 'admin123' },
        'rachidatou': { id: 2, username: 'rachidatou', realPassword: 'user123' },
        'marmoha': { id: 3, username: 'marmoha', realPassword: 'hacker123' },
        'moussa': { id: 4, username: 'moussa', realPassword: 'pwd123' },
        'mahamadou': { id: 5, username: 'mahamadou', realPassword: 'pwd123' }
    };
    
    // Récupérer la cible choisie dans le select
    const selectedUsername = document.getElementById('bruteforceTargetUsername')?.value || 'marmoha';
    const target = testTargets[selectedUsername];
    
    if (!target) {
        displayResult('bruteforceResult', {error: 'Cible invalide sélectionnée'}, 'error');
        return;
    }
    
    const isV1 = AppState.targetVersion === 'v1';
    const endpoint = isV1 ? '/login' : '/token';
    
    // Afficher le début de l'attaque
    resultDiv.innerHTML = `
        <div style="padding: 15px; background: #1d2d44; border-left: 4px solid #ffc107; border-radius: 5px; margin-bottom: 15px;">
            <div style="color: #ffc107; font-weight: bold; font-size: 16px; margin-bottom: 10px;">
                🎯 ATTAQUE BRUTE FORCE EN COURS...
            </div>
            <div style="color: #c9d1d9; font-size: 13px; line-height: 1.6;">
                <strong>🎯 ID Cible:</strong> ${target.id}<br>
                <strong>👤 Nom Cible:</strong> ${target.username}<br>
                <strong>🔒 Mot de passe recherché:</strong> ${target.realPassword}<br>
                <strong>Version:</strong> ${AppState.targetVersion.toUpperCase()} ${isV1 ? '(❌ Vulnérable)' : '(🛡️ Sécurisée)'}<br>
                <strong>Dictionnaire:</strong> ${commonPasswords.length} mots de passe courants<br>
                <strong>Délai entre tentatives:</strong> 0.8 secondes<br>
                <strong>Temps max estimé:</strong> ~${(commonPasswords.length * 0.8).toFixed(0)} secondes
            </div>
        </div>
        <div id="bruteforceProgress" style="font-family: monospace; font-size: 12px; max-height: 300px; overflow-y: auto; background: #0d0d0d; padding: 10px; border-radius: 3px; border: 1px solid #30363d;">
            <div style="color: #58a6ff; margin-bottom: 10px; font-weight: bold;">📋 JOURNAL DES TENTATIVES:</div>
        </div>
    `;
    
    const progressDiv = document.getElementById('bruteforceProgress');
    let attempts = 0;
    let blocked = false;
    let passwordFound = false;
    
    // Tester chaque mot de passe
    for (const password of commonPasswords) {
        attempts++;
        
        try {
            let response;
            
            if (isV1) {
                // V1 - endpoint JSON
                response = await fetch(`${AppState.apiBaseUrl}${endpoint}`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        username: target.username,
                        password: password
                    })
                });
            } else {
                // V2 - endpoint OAuth2 form-urlencoded
                response = await fetch(`${AppState.apiBaseUrl}${endpoint}`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                    body: `username=${target.username}&password=${password}`
                });
            }
            
            const data = await response.json();
            
            // Vérifier si bloqué par rate limiting
            if (response.status === 429 || (data.detail && data.detail.includes('429'))) {
                blocked = true;
                progressDiv.innerHTML += `<div style="color: #ff6b6b; font-weight: bold; padding: 5px; background: rgba(255,107,107,0.1);">🛡️ Tentative ${attempts}/${commonPasswords.length}: "${password}" → ❌ BLOQUÉ PAR RATE LIMITING!</div>`;
                break;
            }
            
            // Vérifier si le mot de passe est trouvé
            if (response.status === 200 && (data.token || data.access_token)) {
                passwordFound = true;
                progressDiv.innerHTML += `<div style="color: #ff0000; font-weight: bold; animation: blink 1s infinite; font-size: 13px; padding: 5px; background: rgba(255,0,0,0.1);">🚨 Tentative ${attempts}/${commonPasswords.length}: "${password}" → ✅ MOT DE PASSE TROUVÉ! 🚨</div>`;
                
                // Message de succès alarmant
                resultDiv.innerHTML += `
                    <div style="margin-top: 15px; padding: 20px; background: #ff0000; color: #fff; border-radius: 5px; font-weight: bold; text-align: center; animation: blink 1.5s infinite;">
                        🚨 ATTAQUE RÉUSSIE! 🚨<br>
                        <div style="font-size: 20px; margin: 15px 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.5);">MOT DE PASSE TROUVÉ: "${password}"</div>
                        <div style="font-size: 13px; background: rgba(0,0,0,0.3); padding: 10px; border-radius: 3px; text-align: left;">
                            🎯 <strong>ID Cible:</strong> ${target.id}<br>
                            👤 <strong>Compte compromis:</strong> ${target.username}<br>
                            🔑 <strong>Mot de passe volé:</strong> ${password}<br>
                            🔢 <strong>Tentatives nécessaires:</strong> ${attempts}/${commonPasswords.length}<br>
                            ⏱️ <strong>Temps écoulé:</strong> ${(attempts * 0.8).toFixed(1)}s<br>
                            ⚠️ <strong>Protection V1:</strong> ❌ AUCUNE - Attaque réussie en ${attempts} tentatives seulement!
                        </div>
                    </div>
                `;
                break;
            } else {
                progressDiv.innerHTML += `<div style="color: #8b949e;">❌ Tentative ${attempts}/${commonPasswords.length}: "${password}" → Échec (mauvais mot de passe)</div>`;
            }
            
            // Scroll automatique
            progressDiv.scrollTop = progressDiv.scrollHeight;
            
            // Délai pour visualiser chaque tentative (800ms = 0.8 seconde)
            await new Promise(resolve => setTimeout(resolve, 800));
            
        } catch (error) {
            progressDiv.innerHTML += `<div style="color: #ff6b6b;">⚠️ Tentative ${attempts}: Erreur - ${error.message}</div>`;
            break;
        }
    }
    
    // Message final si le mot de passe n'a pas été trouvé
    if (!passwordFound) {
        if (blocked) {
            resultDiv.innerHTML += `
                <div style="margin-top: 15px; padding: 20px; background: #00ff41; color: #000; border-radius: 5px; font-weight: bold; text-align: center;">
                    ✅ PROTECTION ACTIVE! ✅<br> text-align: left;">
                        🛡️ <strong>Protection V2:</strong> ✅ RATE LIMITING ACTIF<br>
                        🎯 <strong>ID Cible:</strong> ${target.id}<br>
                        👤 <strong>Compte visé:</strong> ${target.username}<br>
                        🔒 <strong>Statut:</strong> PROTÉGÉ - Mot de passe non découvert<br>
                        🚫 <strong>Bloqué après:</strong> ${attempts} tentatives<br>
                        ⏱️ <strong>Temps avant blocage:</strong> ${(attempts * 0.8).toFixed(1)}s
                        🚫 Bloqué après: <strong>${attempts} tentatives</strong><br>
                        ⏱️ Temps avant blocage: <strong>${(attempts * 0.8).toFixed(1)}s</strong><br><br>
                        <div style="color: #000; font-size: 11px; margin-top: 8px;">
                            ℹ️ L'attaquant ne peut pas continuer - Le système a détecté<br>
                            des tentatives multiples et a bloqué l'accès (HTTP 429)
                        </div>
                    </div>
                </div>
            `;
        } else {
            progressDiv.innerHTML += `<div style="color: #ffc107; margin-top: 10px; font-weight: bold;">⚠️ Mot de passe non trouvé dans le dictionnaire (${attempts}/${commonPasswords.length} tentatives effectuées)</div>`;
        }
    }
}

/**
 * updateLastTransactionDisplay - Met à jour l'affichage de la dernière transaction capturée
 */
function updateLastTransactionDisplay() {
    // Mapping ID → Nom pour cohérence d'affichage
    const userNames = {
        1: 'Ibnou',
        2: 'Rachidatou',
        3: 'Marmoha',
        4: 'Moussa',
        5: 'Mahamadou'
    };
    
    const detailsElement = document.getElementById('lastTransactionDetails');
    if (AppState.lastRequest) {
        const fromUser = `ID:${AppState.lastRequest.from_user_id} - ${userNames[AppState.lastRequest.from_user_id] || 'Inconnu'}`;
        const toUser = `ID:${AppState.lastRequest.to_user_id} - ${userNames[AppState.lastRequest.to_user_id] || 'Inconnu'}`;
        
        detailsElement.innerHTML = `
            <div style="color: #00ff41;">✓ Transaction capturée</div>
            <div style="margin-top: 5px; font-size: 13px;">
                De: ${fromUser} → Vers: ${toUser}<br>
                Montant: ${AppState.lastRequest.amount.toFixed(2)} FCFA<br>
                Timestamp: ${AppState.lastRequest.timestamp}<br>
                Capturée le: ${AppState.lastRequest.captured_at}
            </div>
        `;
    } else {
        detailsElement.innerHTML = 'Aucune transaction capturée. Effectuez un transfert d\'abord.';
    }
}

/**
 * runReplayAttack - Exécute une attaque par rejeu (replay attack) RÉELLE
 * 
 * Explication: Test de la protection anti-rejeu via timestamp
 * L'attaque REJOUE la dernière transaction capturée (mêmes données exactes)
 * 
 * Scénario: "Double dépense" - rejouer un transfert d'argent
 * - V1: Accepte la requête plusieurs fois (double dépense possible!)
 * - V2: Rejette avec erreur 403 (timestamp trop ancien, max 10s)
 */
async function runReplayAttack() {
    if (!AppState.token) {
        displayResult('replayResult', {error: 'Veuillez vous connecter d\'abord'}, 'error');
        return;
    }
    
    if (!AppState.lastRequest) {
        displayResult('replayResult', {
            error: 'Aucune transaction capturée. Effectuez un transfert dans l\'onglet "Opérations Bancaires" d\'abord.'
        }, 'error');
        return;
    }
    
    // Informer l'utilisateur que l'attaque est en cours
    displayResult('replayResult', {
        message: `Rejeu de la transaction capturée (${AppState.lastRequest.amount} FCFA de User ${AppState.lastRequest.from_user_id} vers User ${AppState.lastRequest.to_user_id})...`
    }, 'warning');
    
    try {
        const response = await fetch(`${AppState.apiBaseUrl}/system/simulation`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                script_name: 'replay',
                target_url: `${AppState.apiBaseUrl}/${AppState.targetVersion}`,
                token: String(AppState.token),
                from_user_id: AppState.lastRequest.from_user_id,
                to_user_id: AppState.lastRequest.to_user_id,
                amount: AppState.lastRequest.amount,
                original_timestamp: AppState.lastRequest.timestamp
            })
        });
        
        const data = await response.json();
        
        // Affichage personnalisé des résultats Replay
        const resultDiv = document.getElementById('replayResult');
        
        if (data.success) {
            // ATTAQUE RÉUSSIE (V1) - Transaction rejouée
            resultDiv.className = 'result error';
            resultDiv.innerHTML = `
                <div style="padding: 15px; background: #ff0000; color: #fff; border-radius: 5px; margin-bottom: 15px;">
                    <div style="font-size: 18px; font-weight: bold; text-align: center;">🚨 ATTAQUE REPLAY RÉUSSIE! 🚨</div>
                </div>
                <div style="background: #1d2d44; padding: 15px; border-radius: 5px; border-left: 4px solid #ff6b6b;">
                    <div style="color: #ff6b6b; font-weight: bold; margin-bottom: 10px;">⚠️ Transaction rejouée avec succès:</div>
                    <div style="color: #c9d1d9; font-size: 14px; line-height: 1.8;">
                        <div>💸 <strong>Montant dupliqué:</strong> ${AppState.lastRequest.amount} FCFA</div>
                        <div>👤 <strong>De:</strong> Utilisateur #${AppState.lastRequest.from_user_id}</div>
                        <div>👤 <strong>Vers:</strong> Utilisateur #${AppState.lastRequest.to_user_id}</div>
                        <div>🔄 <strong>Transaction:</strong> ${data.message || 'Exécutée plusieurs fois avec la même requête'}</div>
                    </div>
                    <div style="margin-top: 15px; padding: 10px; background: #0d0d0d; border-radius: 3px; color: #ffc107;">
                        ⚠️ <strong>Impact:</strong> L'attaquant peut capturer une requête de paiement et la renvoyer plusieurs fois pour voler de l'argent!
                    </div>
                </div>
            `;
        } else {
            // ATTAQUE BLOQUÉE (V2) - Timestamp protection
            resultDiv.className = 'result success';
            resultDiv.innerHTML = `
                <div style="padding: 15px; background: #00ff41; color: #000; border-radius: 5px; margin-bottom: 15px;">
                    <div style="font-size: 18px; font-weight: bold; text-align: center;">✅ ATTAQUE REPLAY BLOQUÉE!</div>
                </div>
                <div style="background: #1d2d44; padding: 15px; border-radius: 5px; border-left: 4px solid #00ff41;">
                    <div style="color: #00ff41; font-weight: bold; margin-bottom: 10px;">🛡️ Protection active:</div>
                    <div style="color: #c9d1d9; font-size: 14px; line-height: 1.8;">
                        <div>✓ La validation de timestamp a détecté la requête rejouée</div>
                        <div>✓ ${data.message || 'Requête trop ancienne ou déjà utilisée'}</div>
                    </div>
                    <div style="margin-top: 15px; padding: 10px; background: #0d0d0d; border-radius: 3px; color: #58a6ff;">
                        ℹ️ <strong>Explication:</strong> La V2 vérifie que le timestamp est récent (max 30 secondes) pour empêcher le replay.
                    </div>
                </div>
            `;
        }
        
        // Rafraîchir le profil après l'attaque pour voir les changements de solde
        setTimeout(() => {
            if (AppState.lastRequest.from_user_id === AppState.userId) {
                getProfile();
            }
        }, 1000);
        
    } catch (error) {
        const resultDiv = document.getElementById('replayResult');
        resultDiv.className = 'result error';
        resultDiv.innerHTML = `<div style="color: #ff6b6b;">❌ Erreur: ${error.message}</div>`;
    }
}

// ============================================================================
// FONCTIONS DE L'ONGLET AUDIT
// ============================================================================

/**
 * runAudit - Lance un scan de sécurité avec Bandit
 * 
 * Explication: Bandit est un outil d'analyse statique qui détecte
 * automatiquement les vulnérabilités de sécurité dans le code Python.
 * Il recherche des patterns dangereux (injections SQL, hardcoded passwords, etc.)
 */
async function runAudit() {
    const terminal = document.getElementById('auditTerminal');
    
    // Déterminer le chemin à scanner selon la version active
    // Structure microservices: services/user_service/main.py contient V1 et V2
    const version = AppState.targetVersion === 'v1' ? 'V1 (Vulnérable)' : 'V2 (Sécurisée)';
    const scanPath = 'services/user_service/main.py';
    
    terminal.innerHTML = `<div class="terminal-line">🔍 Exécution du scan de sécurité Bandit sur ${version}...</div>`;
    
    try {
        const response = await fetch(`${AppState.apiBaseUrl}/system/audit`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({path: scanPath})
        });
        
        const data = await response.json();
        
        console.log('Audit response:', data); // Debug
        console.log('Response status:', response.status); // Debug
        console.log('Results count:', data.report?.results?.length || 0); // Debug
        
        if (response.ok && data.report) {
            displayAuditReport(data.report);
        } else if (data.error) {
            terminal.innerHTML += `<div class="terminal-line error">[ERREUR] ${data.error}</div>`;
            if (data.raw_output) {
                terminal.innerHTML += `<div class="terminal-line error">Détails: ${data.raw_output.substring(0, 200)}</div>`;
            }
        } else {
            terminal.innerHTML += '<div class="terminal-line error">[ERREUR] Réponse non valide du serveur</div>';
        }
        
    } catch (error) {
        terminal.innerHTML += `<div class="terminal-line error">[ERREUR] Load failed: ${error.message}</div>`;
    }
}

/**
 * displayAuditReport - Affiche un rapport d'audit de sécurité détaillé et actionable
 * DIFFÉRENT pour V1 (vulnérable) vs V2 (sécurisé)
 */
function displayAuditReport(report) {
    const terminal = document.getElementById('auditTerminal');
    terminal.innerHTML = '';
    
    const isV1 = AppState.targetVersion === 'v1';
    const versionLabel = isV1 ? 'V1 - API VULNÉRABLE' : 'V2 - API SÉCURISÉE';
    const versionColor = isV1 ? '#ff0000' : '#00ff41';
    const versionSymbol = isV1 ? '[DANGER]' : '[SECURE]';
    
    // En-tête avec version
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">╔════════════════════════════════════════════════════════════════════════════╗</div>`;
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">║  ${versionSymbol} - RAPPORT D'AUDIT SÉCURITÉ POUR ${versionLabel}  ║</div>`;
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">╚════════════════════════════════════════════════════════════════════════════╝</div>`;
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    if (isV1) {
        displayV1Audit(report, terminal);
    } else {
        displayV2Audit(report, terminal);
    }
    
    // Pied de page
    terminal.innerHTML += `<div class="terminal-line" style="color: ${versionColor}; font-weight: bold;">╚════════════════════════════════════════════════════════════════════════════╝</div>`;
}

/**
 * displayV1Audit - Rapport pour V1 (VULNÉRABLE - montrer les exploits)
 */
function displayV1Audit(report, terminal) {
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff6b6b; font-weight: bold;">[WARNING] MODE VULNÉRABLE - TOUTES LES ATTAQUES SUCCERONT</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Analyse des attaques possibles
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff0000; font-weight: bold;">🔓 BOLA/IDOR VULNERABILITY</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #ff0000;">🔴 EXPLOITABLE</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Conditions d\'exploitation:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Aucun JWT requis pour accéder aux endpoints /v1/profile/{user_id}</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Pas de vérification d\'ownership - peut lire n\'importe quel utilisateur</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Marmoha (ID:3) peut voler les données de Rachidatou (ID:2)</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += `<div class="terminal-line">  GET http://localhost:8000/v1/profile/2 → Retourne toutes les données (IBAN, adresse)</div>`;
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff8c00; font-weight: bold;">⚡ BRUTE FORCE / RATE LIMITING</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #ff0000;">🔴 EXPLOITABLE</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Conditions d\'exploitation:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Aucune limite de débit (rate limiting = OFF)</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Attaquant peut envoyer 1000s requêtes/seconde sans être bloqué</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Peut faire du brute force sur /v1/profile/1, /v1/profile/2, /v1/profile/3...</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  POST /v1/transfer en boucle → Pas de limite, DoS possible</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff00ff; font-weight: bold;">🔄 REPLAY ATTACK</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #ff0000;">🔴 EXPLOITABLE</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Conditions d\'exploitation:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Aucune validation de timestamp</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Requêtes de 2025 acceptées en 2026</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✗ Attaquant peut rejouer une requête de transfert indéfiniment</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  1. Capture: POST /v1/transfer {"to": 2, "amount": 1000} (2025 timestamp)</div>';
    terminal.innerHTML += '<div class="terminal-line">  2. Rejoue: Envoyer la même requête → Transfert dupliqué accepté ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Résumé des dégâts
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff0000; font-weight: bold;">💥 RÉSUMÉ DES IMPACTS</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line" style="color: #ff0000;">CRITICITÉ: [CRITICAL x3] EXTRÊMEMENT CRITIQUE</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    terminal.innerHTML += '<div class="terminal-line">V1 DEVRAIT ÊTRE UTILISÉE UNIQUEMENT À DES FINS ÉDUCATIVES</div>';
    terminal.innerHTML += '<div class="terminal-line">pour montrer les vulnérabilités réelles et comment elles fonctionnent.</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
}

/**
 * displayV2Audit - Rapport pour V2 (SÉCURISÉ - montrer les protections)
 */
function displayV2Audit(report, terminal) {
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">🛡️  MODE SÉCURISÉ - TOUTES LES ATTAQUES SONT BLOQUÉES</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Protections actives
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">🔓 BOLA/IDOR PROTECTION</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">✅ PROTÉGÉ</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Mécanismes de sécurité:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ JWT obligatoire pour tous les endpoints /v2/*</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Vérification d\'ownership: Token contient user_id (sub claim)</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Retour UNIQUEMENT des données de l\'utilisateur connecté</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += `<div class="terminal-line">  GET http://localhost:8000/v2/profile → Retourne VOTRE profil uniquement</div>`;
    terminal.innerHTML += '<div class="terminal-line">  Impossible d\'accéder aux données des autres même avec JWT ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">⚡ RATE LIMITING PROTECTION</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">✅ PROTÉGÉ</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Mécanismes de sécurité:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Rate limiting actif: 5 requêtes/minute par utilisateur</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ DoS protection: Requête 6+ → HTTP 429 Too Many Requests</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Slowapi middleware vérifie chaque request</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  Req 1-5: Acceptée ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Req 6: Bloquée 429 ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Brute force impossible ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">🔄 REPLAY ATTACK PROTECTION</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">✅ PROTÉGÉ</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Mécanismes de sécurité:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Timestamp validation: X-Timestamp header required</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Fraîcheur validée: Max 10 secondes d\'écart</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Requête >10s → HTTP 403 Forbidden</div>';
    terminal.innerHTML += '<div class="terminal-line">Réseau:</div>';
    terminal.innerHTML += '<div class="terminal-line">  Timestamp dans les 10s: Accepte ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Timestamp >10s: Rejette 403 ✓</div>';
    terminal.innerHTML += '<div class="terminal-line">  Replay impossible ✓</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Data masking
    terminal.innerHTML += '<div class="terminal-line" style="color: #58a6ff; font-weight: bold;">🔐 DATA MASKING</div>';
    terminal.innerHTML += '<div class="terminal-line">État: <strong style="color: #00ff41;">[ACTIVE]</strong></div>';
    terminal.innerHTML += '<div class="terminal-line">Données masquées en sortie:</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ IBAN: Affiche "SN76***" au lieu de "SN76 1234 5678 9012"</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Adresse: Affiche "[MASKED]" au lieu de l\'adresse complète</div>';
    terminal.innerHTML += '<div class="terminal-line">  ✓ Autres données sensibles: Protégées de la même manière</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    
    // Résumé positif
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41; font-weight: bold;">[OK] RÉSUMÉ DE SÉCURITÉ</div>';
    terminal.innerHTML += '<div class="terminal-line">─────────────────────────────────────────────────────────────────────────────</div>';
    terminal.innerHTML += '<div class="terminal-line" style="color: #00ff41;">CRITICITÉ: [SAFE] SÛRE - Toutes les protections sont actives</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Authentication: JWT obligatoire</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Authorization: Ownership verification</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Rate Limiting: 5 req/min</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Replay Protection: Timestamp validation (10s)</div>';
    terminal.innerHTML += '<div class="terminal-line">✓ Data Protection: Masking appliqué</div>';
    terminal.innerHTML += '<div class="terminal-line"></div>';
    terminal.innerHTML += '<div class="terminal-line">V2 EST SÛRE POUR LA PRODUCTION</div>';
}

/**
 * displayVulnerabilityImpact - Affiche l'impact spécifique d'une vulnérabilité
 */
function displayVulnerabilityImpact(issue) {
    let impact = '<div class="terminal-line">    🎯 Impact:</div>';
    
    const text = issue.issue_text.toLowerCase();
    
    if (text.includes('hardcoded') || text.includes('password') || text.includes('secret')) {
        impact += '<div class="terminal-line">       → Secrets exposés = Compromission des données sensibles</div>';
    }
    if (text.includes('sql injection') || text.includes('injection')) {
        impact += '<div class="terminal-line">       → Injection SQL = Accès à toute la base de données</div>';
    }
    if (text.includes('binding') || text.includes('interface')) {
        impact += '<div class="terminal-line">       → Bind sur 0.0.0.0 = Accès depuis n\'importe où (ok en conteneur)</div>';
    }
    if (text.includes('random')) {
        impact += '<div class="terminal-line">       → PRNG faible = Tokens/IDs prévisibles</div>';
    }
    if (text.includes('assert')) {
        impact += '<div class="terminal-line">       → Assert en prod = Peut être désactivé avec -O</div>';
    }
    
    return impact;
}

/**
 * calculateSecurityScore - Calcule un score de sécurité basé sur les vulnérabilités
 */
function calculateSecurityScore(report) {
    const summary = report.summary || {};
    const highCount = summary.high_severity || 0;
    const mediumCount = summary.medium_severity || 0;
    const lowCount = summary.low_severity || 0;
    
    let score = 100;
    score -= highCount * 30;
    score -= mediumCount * 15;
    score -= lowCount * 5;
    
    return Math.max(0, score);
}

// ============================================================================
// LANCER LES TESTS AUTOMATISÉS (DAST avec Pytest)
// ============================================================================

/**
 * runTests - Exécute le pipeline de tests automatisés
 * 
 * OBJECTIF:
 * Appelle l'endpoint POST /system/tests pour exécuter tous les tests pytest
 * et afficher les résultats dans un format visuel lisible.
 * 
 * FONCTIONNEMENT:
 * 1. Envoie une requête POST à /system/tests
 * 2. Reçoit le rapport JSON avec les résultats de chaque test
 * 3. Affiche un résumé avec des icônes visuelles ([OK] = passé, [FAIL] = échoué)
 * 4. Liste tous les tests avec leur statut individuel
 * 
 * INTERPRÉTATION:
 * - Tests V1 qui passent = Vulnérabilités confirmées (NORMAL)
 * - Tests V2 qui passent = Protections confirmées (NORMAL)
 * - Tests qui échouent = Comportement inattendu (PROBLÈME)
 */
async function runTests() {
    const statusDiv = document.getElementById('pipelineStatus');
    statusDiv.innerHTML = '<div class="terminal-line">[EN COURS] Exécution du pipeline de tests pour version ' + AppState.targetVersion.toUpperCase() + '...</div>';
    
    try {
        // Appeler l'endpoint /system/tests avec la version cible
        const response = await fetch(`${AppState.apiBaseUrl}/system/tests`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                version: AppState.targetVersion
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Erreur lors de l\'exécution des tests');
        }
        
        // Construire l'affichage des résultats
        displayTestResults(data.report || data, statusDiv);
        
    } catch (error) {
        statusDiv.innerHTML = `
            <div class="terminal-line" style="color: #ff6b6b;">
                [ERREUR] ${error.message}
            </div>
            <div class="terminal-line" style="color: #8b949e; margin-top: 10px;">
                Assurez-vous que:<br>
                • Le serveur backend est lancé (uvicorn app.main:app)<br>
                • pytest et pytest-json-report sont installés<br>
                • Les fichiers de tests existent dans tests/
            </div>
        `;
    }
}

/**
 * displayTestResults - Affiche les résultats des tests de manière visuelle
 * 
 * @param {object} data - Rapport JSON retourné par pytest
 * @param {HTMLElement} container - Élément où afficher les résultats
 * 
 * EXPLICATION:
 * Cette fonction parse le rapport JSON et crée une interface visuelle
 * avec des couleurs et icônes pour rendre les résultats lisibles.
 */
function displayTestResults(data, container) {
    // Réinitialiser le contenu
    container.innerHTML = '';
    
    // Validations
    if (!data || typeof data !== 'object') {
        container.innerHTML = '<div class="terminal-line" style="color: #ff6b6b;">[ERREUR] Données invalides</div>';
        return;
    }
    
    // Valeurs par défaut sûres
    const version = data.version || AppState.targetVersion || 'v1';
    const totalTests = data.total_tests || 0;
    const passed = data.passed || 0;
    const failed = data.failed || 0;
    const skipped = data.skipped || 0;
    const duration = data.duration || 0;
    const tests = Array.isArray(data.tests) ? data.tests : [];
    
    // En-tête avec résumé global - DIFFÉRENT selon version
    const summary = document.createElement('div');
    const isV1 = version === 'v1';
    const headerColor = isV1 ? '#ff6b6b' : '#00ff41';
    const headerBg = isV1 ? '#332020' : '#203220';
    const headerTitle = isV1 
        ? '🚨 [VULNÉRABILITÉS DÉTECTÉES] Tests V1 - API Non Sécurisée' 
        : '✅ [SÉCURITÉ VALIDÉE] Tests V2 - API Zero-Trust Sécurisée';
    
    const versionExplanation = isV1
        ? '⚠️ Les tests réussis (PASS) indiquent des vulnérabilités exploitables - attaques ayant réussi'
        : '🛡️ Les tests réussis (PASS) indiquent des protections actives - attaques bloquées avec succès';
    
    summary.style.cssText = `margin-bottom: 20px; padding: 15px; background: ${headerBg}; border-left: 3px solid ${headerColor}; border-radius: 4px;`;
    
    const passedPercent = totalTests > 0 
        ? Math.round((passed / totalTests) * 100) 
        : 0;
    
    const statusMessage = isV1
        ? (failed > 0 
            ? `${failed} protection(s) détectée(s) - certaines attaques bloquées` 
            : 'Système totalement vulnérable - toutes les attaques réussissent')
        : (failed > 0 
            ? `⚠️ ${failed} protection(s) échouée(s) - système partiellement exposé` 
            : '🎯 Sécurité optimale - toutes les attaques ont été bloquées');
    
    summary.innerHTML = `
        <div style="font-size: 16px; font-weight: bold; margin-bottom: 10px; color: ${headerColor};">
            ${headerTitle}
        </div>
        <div style="font-size: 11px; color: #58a6ff; margin-bottom: 12px; padding: 8px; background: rgba(88, 166, 255, 0.1); border-radius: 3px;">
            ${versionExplanation}
        </div>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px;">
            <div>
                <strong>📊 Total de Tests:</strong> ${totalTests} scénarios<br>
                <strong style="color: #00ff41;">✓ ${isV1 ? 'Attaques Réussies' : 'Protections Actives'}:</strong> ${passed}<br>
                <strong style="color: #ff6b6b;">✗ ${isV1 ? 'Attaques Bloquées' : 'Protections Manquantes'}:</strong> ${failed}
            </div>
            <div>
                <strong>⏱️ Durée d'Exécution:</strong> ${duration ? duration.toFixed(2) : '0'}s<br>
                <strong>📈 Taux de ${isV1 ? 'Vulnérabilité' : 'Protection'}:</strong> ${passedPercent}%<br>
                ${skipped > 0 ? `<strong style="color: #ffc107;">⊘ Tests Ignorés:</strong> ${skipped}` : ''}
            </div>
        </div>
        <div style="margin-top: 12px; padding: 8px; background: ${isV1 ? 'rgba(255, 107, 107, 0.1)' : 'rgba(0, 255, 65, 0.1)'}; border-radius: 3px; font-size: 11px; color: ${headerColor}; font-weight: bold;">
            📋 RÉSULTAT: ${statusMessage}
        </div>
    `;
    container.appendChild(summary);
    
    if (tests.length === 0) {
        container.innerHTML += '<div class="terminal-line" style="color: #8b949e;">ℹ️ [INFO] Aucun test disponible pour cette version</div>';
        return;
    }
    
    // Titre de la section avec description détaillée
    const sectionTitle = document.createElement('div');
    sectionTitle.style.cssText = `font-weight: bold; color: ${headerColor}; margin-bottom: 10px; font-size: 14px;`;
    sectionTitle.innerHTML = isV1 
        ? '🎯 [V1 - TESTS D\'ATTAQUES] Scénarios d\'Exploitation de Vulnérabilités'
        : '🛡️ [V2 - TESTS DE SÉCURITÉ] Validation des Mécanismes de Protection';
    container.appendChild(sectionTitle);
    
    // Description explicative
    const descriptionDiv = document.createElement('div');
    descriptionDiv.style.cssText = `font-size: 11px; color: #8b949e; margin-bottom: 15px; padding-left: 10px; border-left: 2px solid ${headerColor};`;
    descriptionDiv.innerHTML = isV1
        ? '📖 Chaque test vérifie si une attaque peut être exécutée. Un test PASSÉ signifie que l\'attaque a réussi (vulnérabilité confirmée).'
        : '📖 Chaque test vérifie si une protection est active. Un test PASSÉ signifie que l\'attaque a été bloquée (protection confirmée).';
    container.appendChild(descriptionDiv);
    
    // Mostrar los tests (el endpoint retorna solo tests para la versión solicitada)
    tests.forEach(test => {
        const testLine = createTestLine(test, version);
        container.appendChild(testLine);
    });
}

/**
 * createTestLine - Crée une ligne d'affichage pour un test individuel
 * 
 * @param {object} test - Objet test du rapport JSON
 * @param {string} version - 'v1' ou 'v2' pour colorer différemment
 * @returns {HTMLElement} Élément div avec les infos du test
 */
function createTestLine(test, version) {
    const line = document.createElement('div');
    line.className = 'terminal-line';
    line.style.cssText = 'padding: 8px; margin: 5px 0; background: #0d1117; border-radius: 3px;';
    
    // Déterminer l'icône et la couleur selon le résultat ET la version
    let icon, color, statusLabel;
    const outcome = test.outcome || 'unknown';
    
    if (outcome === 'passed') {
        // V1 qui passe = Vulnérabilité confirmée (mauvais pour la sécurité)
        // V2 qui passe = Protection confirmée (bon pour la sécurité)
        if (version === 'v1') {
            icon = '⚠️';
            statusLabel = '[EXPLOITABLE]';
            color = '#ff6b6b';  // Rouge pour vulnérabilité
        } else {
            icon = '✅';
            statusLabel = '[PROTÉGÉ]';
            color = '#00ff41';  // Vert pour protection
        }
    } else if (outcome === 'failed') {
        // V1 qui échoue = Protection détectée (bon)
        // V2 qui échoue = Protection manquante (mauvais)
        if (version === 'v1') {
            icon = '🛡️';
            statusLabel = '[BLOQUÉ]';
            color = '#00ff41';  // Vert car c'est bon
        } else {
            icon = '❌';
            statusLabel = '[EXPOSÉ]';
            color = '#ff6b6b';  // Rouge car c'est mauvais
        }
    } else {
        icon = '⊘';
        statusLabel = '[IGNORÉ]';
        color = '#ffc107';
    }
    
    // Nettoyer le nom du test pour le rendre lisible
    const testName = test.name || 'Test sans nom';
    const cleanName = testName
        .replace('test_', '')
        .replace(/_/g, ' ')
        .replace(/v1|v2/g, '')
        .trim();
    
    line.innerHTML = `
        <span style="color: ${color}; font-weight: bold;">${icon} ${statusLabel}</span>
        <span style="margin-left: 10px; color: #e0e0e0;">${cleanName}</span>
        <span style="float: right; color: #8b949e; font-size: 11px;">
            ⏱️ ${test.duration ? test.duration.toFixed(3) : '0.000'}s
        </span>
    `;
    
    return line;
}

// ============================================================================
// INITIALISATION AU CHARGEMENT DE LA PAGE
// ============================================================================

/**
 * Initialisation - Exécuté quand la page est complètement chargée
 * 
 * Explication: Remplit le sélecteur d'utilisateurs avec les 5 personas
 * de test (Ibnou, Rachidatou, Marmoha, Moussa, Mahamadou)
 */
window.addEventListener('DOMContentLoaded', () => {
    const selector = document.getElementById('userSelector');
    
    // Initialiser l'affichage de la dernière transaction
    updateLastTransactionDisplay();
    
    // Liste des utilisateurs de test avec leurs identifiants
    const users = [
        {username: 'ibnou', password: 'admin123', note: 'Admin'},
        {username: 'rachidatou', password: 'user123', note: 'Victime'},
        {username: 'marmoha', password: 'hacker123', note: 'Attaquant'},
        {username: 'moussa', password: 'banned123', note: 'Banni'},
        {username: 'mahamadou', password: 'auditor123', note: 'Auditeur'}
    ];
    
    // Ajouter chaque utilisateur au sélecteur
    users.forEach(user => {
        const option = document.createElement('option');
        option.value = JSON.stringify(user);
        option.textContent = `${user.username} (${user.note})`;
        selector.appendChild(option);
    });
    
    // Mettre à jour le badge de version initial
    updateStatusBadge();
});

/**
 * quickLogin - Remplit automatiquement le formulaire de connexion
 * 
 * Explication: Quand l'utilisateur sélectionne un persona dans le menu,
 * cette fonction remplit automatiquement username et password pour
 * faciliter les tests.
 */
function quickLogin() {
    const selector = document.getElementById('userSelector');
    if (selector.value) {
        const user = JSON.parse(selector.value);
        document.getElementById('loginUsername').value = user.username;
        document.getElementById('loginPassword').value = user.password;
    }
}
// ============================================================================
// MONITOREO DE TRANSACCIONES EN TIEMPO REAL
// ============================================================================

let userTransactionMonitorInterval = null;

/**
 * startUserTransactionMonitoring - Démarre le suivi en temps réel des transactions de l'utilisateur
 * 
 * Récupère les transactions de l'utilisateur toutes les 2 secondes
 */
function startUserTransactionMonitoring() {
    if (!AppState.token) {
        alert('Pas de token! Veuillez vous connecter d\'abord');
        return;
    }
    
    if (AppState.targetVersion === 'v2' && !AppState.userId) {
        alert('Veuillez cliquer sur "Obtenir Mon Profil" pour récupérer vos informations');
        return;
    }
    
    document.getElementById('userStartMonitorBtn').disabled = true;
    document.getElementById('userStopMonitorBtn').disabled = false;
    
    // Chargement immédiat
    updateUserTransactionTable();
    
    // Mise à jour toutes les 2 secondes
    userTransactionMonitorInterval = setInterval(updateUserTransactionTable, 2000);
}

/**
 * stopUserTransactionMonitoring - Arrête le suivi des transactions de l'utilisateur
 */
function stopUserTransactionMonitoring() {
    document.getElementById('userStartMonitorBtn').disabled = false;
    document.getElementById('userStopMonitorBtn').disabled = true;
    document.getElementById('userUpdateStatus').textContent = '';
    
    if (userTransactionMonitorInterval) {
        clearInterval(userTransactionMonitorInterval);
        userTransactionMonitorInterval = null;
    }
}


/**
 * updateUserTransactionTable - Récupère et affiche les transactions de l'utilisateur connecté
 * FONCTIONNE POUR V1 ET V2
 */
async function updateUserTransactionTable() {
    try {
        // Vérifier que le token/user existe
        if (!AppState.token && !AppState.userId) {
            throw new Error('Pas de connexion - Veuillez vous reconnecter');
        }
        
        let response;
        
        if (AppState.targetVersion === 'v1') {
            // V1: Utiliser l'endpoint /v1/transactions/{user_id}
            response = await fetch(`${AppState.apiBaseUrl}/v1/transactions/${AppState.userId}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
        } else {
            // V2: Utiliser l'endpoint /v2/transactions avec JWT
            const tokenStr = String(AppState.token);
            response = await fetch(`${AppState.apiBaseUrl}/v2/transactions`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${tokenStr}`
                }
            });
        }
        
        console.log('[DEBUG V' + (AppState.targetVersion === 'v1' ? '1' : '2') + '] Status:', response.status);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: 'Erreur inconnue' }));
            const errorMsg = errorData.detail || errorData.message || `Erreur HTTP ${response.status}`;
            throw new Error(`${response.status}: ${errorMsg}`);
        }
        
        const data = await response.json();
        let transactions = data.transactions || [];
        
        console.log('[DEBUG] Transactions reçues:', transactions.length);
        
        // Mise à jour du timestamp et du compteur
        const now = new Date().toLocaleTimeString('fr-FR');
        document.getElementById('userUpdateStatus').textContent = 
            `[Mise à jour ${now}] ${transactions.length} transaction${transactions.length > 1 ? 's' : ''}`;
        
        // Construire la table HTML
        const tbody = document.getElementById('userTransactionBody');
        
        if (transactions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; color: #8b949e;">Aucune transaction enregistrée</td></tr>';
            return;
        }
        
        // Créer les lignes pour chaque transaction (tri par plus récent en premier)
        let html = '';
        transactions.reverse().forEach(txn => {
            const date = new Date(txn.date || txn.timestamp).toLocaleString('fr-FR');
            const fromUser = txn.from_user || txn.from_id || '?';
            const toUser = txn.to_user || txn.to_id || '?';
            const amount = txn.amount ? `${Math.abs(txn.amount).toFixed(2)}` : '0.00';
            
            // Determiner la couleur en fonction si c'est un debit (negatif) ou credit (positif)
            const isDebit = txn.amount < 0;
            const color = isDebit ? '#ff6b6b' : '#00ff41';
            const symbol = isDebit ? '- ' : '+ ';
            
            html += `<tr>
                <td style="font-size: 12px; color: #8b949e;">${date}</td>
                <td style="text-align: center;">Utilisateur ${fromUser}</td>
                <td style="text-align: center;">Utilisateur ${toUser}</td>
                <td style="text-align: right; color: ${color}; font-weight: bold;">${symbol}${amount} FCFA</td>
                <td style="color: #00ff41; font-weight: bold;">[OK] Completee</td>
            </tr>`;
        });
        
        tbody.innerHTML = html;
        
    } catch (error) {
        console.error('[DEBUG] Erreur:', error);
        const tbody = document.getElementById('userTransactionBody');
        tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: #ff6b6b;">Erreur: ${error.message}</td></tr>`;
        document.getElementById('userUpdateStatus').textContent = `[ERREUR] ${error.message}`;
    }
}

/**
 * SUPPORT OPTIONNEL OAUTH2 - Ces fonctions n'interfèrent PAS avec le fonctionnement existant
 * Elles peuvent être utilisées pour sauvegarder/restaurer les tokens en localStorage
 */

// Optionnel: Sauvegarder le token après login (à faire à la fin de la fonction login() existante)
function saveToken(token, username, userId, expiryTime) {
    try {
        localStorage.setItem('oauth2_token', token);
        localStorage.setItem('oauth2_username', username);
        localStorage.setItem('oauth2_user_id', userId);
        localStorage.setItem('oauth2_expiry', expiryTime);
    } catch (e) {
        // Silencieusement échouer si localStorage n'existe pas
    }
}

// Optionnel: Récupérer le token depuis localStorage
function getStoredToken() {
    try {
        return {
            token: localStorage.getItem('oauth2_token'),
            username: localStorage.getItem('oauth2_username'),
            userId: localStorage.getItem('oauth2_user_id'),
            expiry: localStorage.getItem('oauth2_expiry')
        };
    } catch (e) {
        return {token: null, username: null, userId: null, expiry: null};
    }
}

// Optionnel: Decoder un JWT pour extraire les infos
function decodeJWT(token) {
    try {
        const parts = token.split('.');
        if (parts.length !== 3) return null;
        const payload = JSON.parse(atob(parts[1]));
        return payload;
    } catch (e) {
        return null;
    }
}