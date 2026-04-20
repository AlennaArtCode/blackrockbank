import secrets
import string
import jwt
import httpx
import os
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from redis import Redis
from dotenv import load_dotenv

load_dotenv()

# Configuración de Redis
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
redis_client = Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# Configuración JWT
SECRET_KEY = os.getenv("SECRET_KEY", "BLACKROCK_ULTRA_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Habbo API Base
HABBO_API_URL = "https://www.habbo.es/api/public/users?name="

def generate_otp(length=8):
    """Genera un código alfanumérico seguro para el Motto."""
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def fetch_habbo_motto(username: str):
    """Consulta la API de Habbo para obtener el Motto del usuario."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{HABBO_API_URL}{username}")
            
            if response.status_code == 429:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Habbo API rate limit reached. Intente más tarde."
                )
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuario de Habbo no encontrado."
                )
            
            data = response.json()
            return data.get("motto", "")
            
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Error al conectar con la API de Habbo: {exc}"
            )

async def request_otp_logic(username: str):
    otp = generate_otp()
    # Guardar en Redis con TTL de 5 minutos
    redis_client.setex(f"otp:{username}", 300, otp)
    return otp

async def verify_habbo_otp_logic(username: str):
    stored_otp = redis_client.get(f"otp:{username}")
    
    if not stored_otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código expirado o no solicitado."
        )
    
    current_motto = await fetch_habbo_motto(username)
    
    # Verificación (Case insensitive por seguridad de tipografía en Habbo)
    if current_motto.strip().upper() == stored_otp.upper():
        # Generar JWT
        token = create_access_token({"sub": username})
        # Limpiar Redis tras éxito
        redis_client.delete(f"otp:{username}")
        return token
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El Motto de Habbo no coincide con el código generado."
        )
