from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .database import get_db, engine, Base
from . import models, schemas, auth, notifications
from .engine import blackrock_engine
import uvicorn
from fastapi import BackgroundTasks
from fastapi.responses import JSONResponse
from decimal import Decimal

app = FastAPI(title="BlackRock Banco - Central Bank API")

# Inicialización de la DB (Para producción usar Alembic)
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Sovereign Ledger Online: Tablas sincronizadas.")

@app.get("/")
async def root():
    return {"message": "BlackRock Habbo API is Operational", "status": "Secure"}

# --- Endpoints de Autenticación Passwordless (Habbo OTP) ---

@app.post("/auth/request-otp/{username}")
async def request_otp(username: str):
    otp = await auth.request_otp_logic(username)
    return {
        "message": "Código generado. Por favor, ponlo en tu misión (motto) de Habbo.",
        "otp": otp,
        "expires_in": "5 minutos"
    }

@app.post("/auth/verify/{username}")
async def verify_otp(username: str, background_tasks: BackgroundTasks):
    token = await auth.verify_habbo_otp_logic(username)
    
    response = JSONResponse(content={
        "message": "Autenticación exitosa. Bienvenido a BlackRock.",
        "username": username
    })
    
    # Notificar inicio de sesión
    background_tasks.add_task(notifications.notify_security_log, username, "Acceso exitoso al portal")
    # Emitir JWT en una cookie HttpOnly para máxima seguridad
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=True, # Requiere HTTPS en producción
        samesite="lax",
        max_age=3600
    )
    
    return response

# --- Tareas en Segundo Plano (DeFi Engine) ---

async def update_market_rates(db: AsyncSession):
    """Tarea que recalcula las tasas sin bloquear al usuario."""
    result = await db.execute(select(models.MarketState).limit(1))
    market = result.scalar_one_or_none()
    
    if market:
        rates = blackrock_engine.calculate_rates(
            Decimal(str(market.total_liquidity)),
            Decimal(str(market.total_borrowed))
        )
        
        market.current_borrow_rate = float(rates["borrow_rate"])
        market.current_supply_rate = float(rates["supply_rate"])
        await db.commit()
        
        # Notificar alerta de liquidez
        await notifications.notify_liquidity_alert(
            float(rates["utilization"]), 
            float(rates["borrow_rate"])
        )
        print(f"Tasas Actualizadas: Borrow {market.current_borrow_rate}%")

# --- Endpoints de Transacciones & Mercado ---

@app.post("/transactions/", response_model=schemas.TransactionOut)
async def create_transaction(
    trans: schemas.TransactionCreate, 
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    # 1. Registrar Transacción
    db_trans = models.Transaction(
        user_id=trans.user_id,
        amount=trans.amount,
        type=trans.type,
        description=trans.description
    )
    db.add(db_trans)
    
    # 2. Actualizar Liquidez en MarketState
    result = await db.execute(select(models.MarketState).limit(1))
    market = result.scalar_one_or_none()
    
    if market:
        if trans.type == "DEPOSITO":
            market.total_liquidity += trans.amount
        elif trans.type == "PRESTAMO":
            market.total_borrowed += trans.amount
    
    await db.commit()
    await db.refresh(db_trans)
    
    # 3. Obtener nombre de usuario para la notificación
    result_user = await db.execute(select(models.User).where(models.User.id == trans.user_id))
    user = result_user.scalar_one_or_none()
    username = user.username if user else "Desconocido"
    
    # 4. Lanzar notificaciones en segundo plano
    background_tasks.add_task(notifications.notify_transaction, username, trans.amount, trans.type, trans.description)
    background_tasks.add_task(update_market_rates, db)
    
    return db_trans

@app.get("/market/status")
async def get_market_status(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.MarketState).limit(1))
    market = result.scalar_one_or_none()
    return market

# --- Endpoints de Usuario ---

@app.post("/users/", response_model=schemas.UserOut)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    db_user = models.User(habbo_id=user.habbo_id, username=user.username)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

# --- Endpoints de Operaciones (Staff Log) ---

@app.post("/shifts/clock-in/{habbo_id}")
async def clock_in(habbo_id: str, db: AsyncSession = Depends(get_db)):
    # Buscar usuario
    result = await db.execute(select(models.User).where(models.User.habbo_id == habbo_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    new_shift = models.Shift(user_id=user.id)
    db.add(new_shift)
    await db.commit()
    return {"status": "Turno Iniciado", "start_time": new_shift.start_time}

# --- Ejecución ---

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
