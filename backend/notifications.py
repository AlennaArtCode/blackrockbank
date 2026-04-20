import httpx
import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

# Webhook URLs (Configuradas en el archivo .env)
DISCORD_WEBHOOK_TRANSACTIONS = os.getenv("DISCORD_WEBHOOK_TRANSACTIONS")
DISCORD_WEBHOOK_ALERTS = os.getenv("DISCORD_WEBHOOK_ALERTS")
DISCORD_WEBHOOK_SECURITY = os.getenv("DISCORD_WEBHOOK_SECURITY")

# Habbo Imaging API para avatares
HABBO_AVATAR_URL = "https://www.habbo.es/habbo-imaging/avatarimage?user={}&size=m&head_direction=3&gesture=sml"

async def send_discord_notification(webhook_url: str, embed: dict):
    """Envía un mensaje embebido a Discord de forma asíncrona."""
    if not webhook_url:
        print("Advertencia: Webhook de Discord no configurado.")
        return

    async with httpx.AsyncClient() as client:
        try:
            payload = {"embeds": [embed]}
            response = await client.post(webhook_url, json=payload)
            response.raise_for_status()
        except Exception as e:
            print(f"Error al enviar notificación a Discord: {e}")

async def notify_transaction(username: str, amount: float, trans_type: str, description: str = ""):
    """Notifica transacciones financieras (Depósitos/Préstamos)."""
    color = 0x2ECC71 if trans_type == "DEPOSITO" else 0xE74C3C # Verde para depósito, Rojo para préstamo/retiro
    
    embed = {
        "title": f"📑 Nueva Transacción - {trans_type}",
        "description": f"Se ha registrado un movimiento en **BlackRock Banco Central**.",
        "color": color,
        "fields": [
            {"name": "👤 Usuario", "value": f"`{username}`", "inline": True},
            {"name": "💰 Monto", "value": f"**{amount} CR**", "inline": True},
            {"name": "📝 Concepto", "value": description or "Sin descripción", "inline": False}
        ],
        "thumbnail": {"url": HABBO_AVATAR_URL.format(username)},
        "footer": {"text": "BlackRock Financial Group | Sistema de Auditoría Real-Time"}
    }
    
    await send_discord_notification(DISCORD_WEBHOOK_TRANSACTIONS, embed)

async def notify_liquidity_alert(utilization: float, borrow_rate: float):
    """Notifica cambios críticos en la liquidez del mercado."""
    color = 0xF1C40F if utilization < 0.8 else 0xE67E22 # Amarillo o Naranja
    
    embed = {
        "title": "⚠️ Alerta de Liquidez - BlackRock Engine",
        "description": "El motor algorítmico ha recalculado las tasas de interés.",
        "color": color,
        "fields": [
            {"name": "📈 Utilización", "value": f"{utilization * 100:.2f}%", "inline": True},
            {"name": "🏦 Tasa Préstamo", "value": f"{borrow_rate * 100:.2f}%", "inline": True}
        ],
        "footer": {"text": "BlackRock Algorithmic Monitoring"}
    }
    
    await send_discord_notification(DISCORD_WEBHOOK_ALERTS, embed)

async def notify_security_log(username: str, event: str):
    """Notifica eventos de seguridad y acceso."""
    embed = {
        "title": "🛡️ Registro de Seguridad",
        "description": f"Evento detectado: **{event}**",
        "color": 0x3498DB, # Azul
        "fields": [
            {"name": "👤 Usuario", "value": f"`{username}`", "inline": True}
        ],
        "thumbnail": {"url": HABBO_AVATAR_URL.format(username)},
        "footer": {"text": "BlackRock Security Protocol"}
    }
    
    await send_discord_notification(DISCORD_WEBHOOK_SECURITY, embed)
