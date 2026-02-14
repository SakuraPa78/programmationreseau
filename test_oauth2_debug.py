"""Test minimal OAuth2 pour diagnostic"""
from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

app = FastAPI(title="Test OAuth2")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    return {"access_token": "fake_token", "token_type": "bearer"}

@app.get("/secure")
async def secure_endpoint(token: str = Depends(oauth2_scheme)):
    return {"message": "secure", "token": token}

if __name__ == "__main__":
    import uvicorn
    import json
    
    # Generate OpenAPI schema
    schema = app.openapi()
    
    print("\n" + "="*60)
    print("DIAGNOSTIC OAuth2")
    print("="*60)
    
    security_schemes = schema.get("components", {}).get("securitySchemes", {})
    
    if security_schemes:
        print("✅ OAuth2 DÉTECTÉ dans le schéma OpenAPI")
        print(f"\nSchémas de sécurité trouvés:")
        for name, scheme in security_schemes.items():
            print(f"  - {name}: {scheme.get('type')}")
            print(f"    Details: {json.dumps(scheme, indent=6)}")
    else:
        print("❌ AUCUN schéma de sécurité trouvé!")
        print("\nContenu de 'components':")
        print(json.dumps(schema.get("components", {}), indent=2))
    
    print("\n" + "="*60)
    print("Lancement du serveur de test sur http://127.0.0.1:9000")
    print("Ouvrez http://127.0.0.1:9000/docs pour voir l'interface")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="127.0.0.1", port=9000)
