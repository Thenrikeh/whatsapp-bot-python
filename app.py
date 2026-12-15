"""Servidor do bot: recebe mensagens do WhatsApp (webhook) e responde.

Rodar:  python app.py
"""
import hashlib
import hmac
import logging

from flask import Flask, abort, jsonify, request

import config
from conversa import Conversa
from sessoes import Sessoes
from whatsapp_api import WhatsAppAPI

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("bot")

app = Flask(__name__)
whatsapp = WhatsAppAPI()
sessoes = Sessoes()
conversa = Conversa(sessoes)


# ---------------------------------------------------------------------- #
# 1) Verificação do webhook (a Meta chama isso uma vez ao configurar)
# ---------------------------------------------------------------------- #
@app.get("/webhook")
def verificar_webhook():
    if (request.args.get("hub.mode") == "subscribe"
            and request.args.get("hub.verify_token") == config.VERIFY_TOKEN):
        log.info("Webhook verificado com sucesso!")
        return request.args.get("hub.challenge", ""), 200
    return "Token inválido", 403


# ---------------------------------------------------------------------- #
# 2) Recebimento de mensagens
# ---------------------------------------------------------------------- #
def assinatura_valida(req) -> bool:
    if not config.APP_SECRET:
        return True  # validação desligada
    assinatura = req.headers.get("X-Hub-Signature-256", "")
    esperado = "sha256=" + hmac.new(
        config.APP_SECRET.encode(), req.get_data(), hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(assinatura, esperado)


def extrair_texto(msg: dict) -> str | None:
    tipo = msg.get("type")
    if tipo == "text":
        return msg["text"]["body"]
    if tipo == "interactive":
        inter = msg["interactive"]
        if inter.get("type") == "button_reply":
            return inter["button_reply"]["id"]
        if inter.get("type") == "list_reply":
            return inter["list_reply"]["id"]
    if tipo == "button":  # clique em botão de template
        return msg["button"]["text"]
    return None


@app.post("/webhook")
def receber_webhook():
    if not assinatura_valida(request):
        abort(403)

    body = request.get_json(silent=True) or {}

    for entry in body.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})

            # "statuses" = avisos de entregue/lida das NOSSAS mensagens; ignoramos
            for msg in value.get("messages", []):
                processar_mensagem(msg, value)

    # Sempre responder 200 rápido, senão a Meta fica reenviando
    return "OK", 200


def processar_mensagem(msg: dict, value: dict) -> None:
    message_id = msg.get("id")
    telefone = msg.get("from")

    if sessoes.ja_processada(message_id):
        return

    texto = extrair_texto(msg)
    nome_perfil = (value.get("contacts") or [{}])[0].get("profile", {}).get("name")
    log.info("📩 %s (%s): %s", telefone, nome_perfil, texto)

    try:
        whatsapp.marcar_como_lida(message_id)
    except Exception:
        log.warning("Não consegui marcar como lida")

    if texto is None:
        respostas = ["Por enquanto eu só entendo mensagens de texto 😅"]
    else:
        respostas = conversa.responder(telefone, texto)

    for r in respostas:
        try:
            whatsapp.enviar_texto(telefone, r)
            log.info("📤 %s: %s", telefone, r.replace("\n", " ")[:80])
        except Exception:
            log.exception("Falha ao enviar resposta para %s", telefone)


# ---------------------------------------------------------------------- #
# 3) Endpoint para o BOT iniciar conversa com alguém
#    POST /enviar  {"telefone": "5511999999999", "nome": "Maria"}
# ---------------------------------------------------------------------- #
@app.post("/enviar")
def iniciar_conversa():
    dados = request.get_json(silent=True) or {}
    telefone = dados.get("telefone")
    if not telefone:
        return jsonify(erro="Informe o 'telefone' (ex: 5511999999999)"), 400

    nome = dados.get("nome")
    template = dados.get("template", "hello_world")
    idioma = dados.get("idioma", "en_US" if template == "hello_world" else "pt_BR")
    parametros = dados.get("parametros")

    try:
        resp = whatsapp.enviar_template(telefone, template, idioma, parametros)
    except Exception as e:
        return jsonify(erro=str(e)), 502

    conversa.iniciar(telefone, nome)
    return jsonify(ok=True, resposta=resp)


@app.get("/")
def health():
    return "Bot do WhatsApp rodando 🤖"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
