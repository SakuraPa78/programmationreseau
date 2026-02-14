"""Test de génération du schéma OpenAPI du gateway"""
import sys
import json

# Importer le gateway
sys.path.insert(0, '/Users/a/Documents/CoursMaster1_ESMT/Course_Programmation_Network/Projet_Esmt_Network 2')
from gateway.main import app

print("\n" + "="*60)
print("TEST DE GÉNÉRATION DU SCHÉMA OPENAPI DU GATEWAY")
print("="*60)

# Générer le schéma
schema = app.openapi()

print(f"\nTitre: {schema.get('info', {}).get('title')}")
print(f"Version: {schema.get('info', {}).get('version')}")

# Vérifier les components
components = schema.get("components", {})
print(f"\nComponents présent: {bool(components)}")
print(f"Clés dans components: {list(components.keys())}")

# Vérifier securitySchemes
security_schemes = components.get("securitySchemes", {})

if security_schemes:
    print("\n✅ OAuth2 DÉTECTÉ dans le schéma OpenAPI")
    print(f"\nSchémas de sécurité trouvés:")
    for name, scheme in security_schemes.items():
        print(f"  - {name}: {scheme.get('type')}")
        print(f"    Details: {json.dumps(scheme, indent=6)}")
else:
    print("\n❌ AUCUN schéma de sécurité trouvé!")
    
    # Vérifier les routes
    print("\nAnalyse des routes pour détecter OAuth2:")
    for path, methods in schema.get("paths", {}).items():
        for method, details in methods.items():
            if isinstance(details, dict):
                # Vérifier la sécurité dans la route
                security = details.get("security", [])
                parameters = details.get("parameters", [])
                
                # Chercher oauth2_scheme dans les paramètres
                has_oauth = any("Authorization" in str(p) or "Bearer" in str(p) for p in parameters)
                
                if security or has_oauth:
                    print(f"  - {method.upper()} {path}")
                    if security:
                        print(f"    Security: {security}")
                    if parameters:
                        auth_params = [p for p in parameters if "Authorization" in str(p) or "Bearer" in str(p)]
                        if auth_params:
                            print(f"    Auth params: {auth_params}")

print("\n" + "="*60 + "\n")
