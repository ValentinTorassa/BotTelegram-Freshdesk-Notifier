import logging
import os

from dotenv import load_dotenv
from flask import Flask, request
import requests
from flask_cors import CORS

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)


TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')

if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
    raise RuntimeError(
        "Faltan TELEGRAM_BOT_TOKEN y/o TELEGRAM_CHAT_ID. "
        "Crea un archivo .env en la VPS (ver .env.example)."
    )


@app.route('/ticket-creado', methods=['POST'])
def ticket_creado():
    data = request.get_json()

    ticket_id = data.get('ticket_id')
    subject = data.get('subject')
    ticket_url = data.get('ticket_url')
    status = data.get('status')
    priority = data.get('priority')

    agent_name = data.get('ticket', {}).get('agent', {}).get('name', 'No asignado')
    group_name = data.get('ticket', {}).get('group', {}).get('name', 'Sin grupo')
    contact_name = data.get('ticket', {}).get('contact', {}).get('name', 'Sin nombre')
    contact_email = data.get('ticket', {}).get('contact', {}).get('email', 'Sin email')

    message = f"""📬 *Nuevo Ticket en Freshdesk*\n
🎫 *ID:* {ticket_id}
📝 *Asunto:* {subject}
🔗 [Ver Ticket]({ticket_url})
⚙️ *Estado:* {status}
🚨 *Prioridad:* {priority}
👤 *Cliente:* {contact_name} ({contact_email})
👨‍💼 *Agente:* {agent_name}
👥 *Grupo:* {group_name}
"""
    return enviar_mensaje(message)


@app.route('/ticket-actualizado', methods=['POST'])
def ticket_actualizado():
    data = request.get_json()

    ticket_id = data.get('ticket_id')
    subject = data.get('subject')
    ticket_url = data.get('ticket_url')
    nuevo_estado = data.get('status')
    agente = data.get('ticket', {}).get('agent', {}).get('name', 'No asignado')
    contact_name = data.get('ticket', {}).get('contact', {}).get('name', 'Sin nombre')
    contact_email = data.get('ticket', {}).get('contact', {}).get('email', 'Sin email')

    message = f"""🔄 *Ticket actualizado en Freshdesk*\n
🎫 *ID:* {ticket_id}
📝 *Asunto:* {subject}
⚙️ *Nuevo Estado:* {nuevo_estado}
🔗 [Ver Ticket]({ticket_url})
👨‍💼 *Agente:* {agente}
👤 *Cliente:* {contact_name} ({contact_email})
"""
    return enviar_mensaje(message)

@app.route('/ticket-pendiente', methods=['POST'])
def ticket_pendiente():
    data = request.get_json()

    ticket_id = data.get('ticket_id')
    subject = data.get('subject')
    status = data.get('status')
    due_by = data.get('due_by')
    agente = data.get('ticket', {}).get('agent', {}).get('name', 'No asignado')
    contact_name = data.get('ticket', {}).get('contact', {}).get('name', 'Sin nombre')
    contact_email = data.get('ticket', {}).get('contact', {}).get('email', 'Sin email')

    message = f"""⏰ *Ticket pendiente de respuesta del agente*\n
🎫 *ID:* {ticket_id}
📝 *Asunto:* {subject}
📅 *Vence:* {due_by}
⚙️ *Estado:* {status}
👤 *Cliente:* {contact_name} ({contact_email})
👨‍💼 *Agente:* {agente}
"""
    return enviar_mensaje(message)


@app.route('/contacto-web', methods=['POST'])
def contacto_web():
    data = request.get_json()

    nombre = data.get("from_name")
    email = data.get("from_email")
    empresa = data.get("company", "No especificada")
    mensaje = data.get("message")

    telegram_msg = f"""📩 *Nuevo mensaje desde el Portafolio Web*\n
👤 *Nombre:* {nombre}
📧 *Email:* {email}
🏢 *Empresa:* {empresa}
💬 *Mensaje:*\n{mensaje}
"""

    return enviar_mensaje(telegram_msg)



@app.route('/test', methods=['GET'])
def test_telegram():
    message = "🧪 *Prueba exitosa!* Este es un mensaje de test desde tu bot de Telegram."
    return enviar_mensaje(message)


def enviar_mensaje(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown',
        'disable_web_page_preview': True
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
    except requests.RequestException as exc:
        logger.exception("Fallo de red al contactar Telegram")
        return f'Error de red: {exc}', 500

    if response.status_code == 200:
        return 'Mensaje enviado con éxito', 200

    logger.error("Telegram respondio %s: %s", response.status_code, response.text)
    return f'Error al enviar mensaje: {response.text}', 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)




    #    - Agregar una acción de tipo "Webhook"
    #    - Método: POST
    #    - URL: https://LINKRENDER/ticket-pendiente
    #    - Encabezado (Header): 
    #         Content-Type: application/json
    #    - Cuerpo (Body del JSON):
    #
    #    {
    #      "ticket_id": "{{ticket.id}}",
    #      "subject": "{{ticket.subject}}",
    #      "status": "{{ticket.status}}",
    #      "due_by": "{{ticket.due_by}}",
    #      "ticket": {
    #        "agent": { "name": "{{ticket.agent.name}}" },
    #        "contact": {
    #          "name": "{{ticket.contact.name}}",
    #          "email": "{{ticket.contact.email}}"
    #        }
    #      }
    #    }
