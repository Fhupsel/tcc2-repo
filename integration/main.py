from fastapi import FastAPI, Request
import requests
import logging
import os 

# Configuração de logs
logging.basicConfig(level=logging.INFO, filename="/opt/glpi-integracao/api.log", filemode="a", format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("GLPI-Integrator")

app = FastAPI()

# --- CONFIGURAÇÃO DO TELEGRAM (Variáveis de ambiente) ---
# O código tenta pegar do sistema. Se não achar, usa "None" ou dá erro.
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Verificação de segurança ao iniciar
if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    logger.warning("ATENCAO: Tokens do Telegram nao configurados nas variaveis de ambiente!")

@app.post("/webhook")
async def glpi_webhook(request: Request):
    try:
        data = await request.json()
        logger.info(f"Recebido: {data}")

        # Adapte estas chaves conforme o JSON que o GLPI envia
        ticket_id = data.get('id', 'N/A')
        title = data.get('name', 'Sem Título')
        status = data.get('status', 'Atualizado')

        msg = (
            f"🚨 *GLPI - Novo Chamado*\n\n"
            f"🆔 ID: `{ticket_id}`\n"
            f"📌 Título: {title}\n"
            f"📊 Status: {status}"
        )

        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "Markdown"}

        requests.post(url, json=payload)
        return {"status": "sent"}

    except Exception as e:
        logger.error(f"Erro: {e}")
        return {"status": "error", "detail": str(e)}