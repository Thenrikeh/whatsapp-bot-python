"""Cliente simples para a WhatsApp Cloud API (oficial da Meta)."""
import logging

import requests

import config

log = logging.getLogger(__name__)


class WhatsAppAPI:
    def __init__(self, token: str = None, phone_number_id: str = None, version: str = None):
        self.token = token or config.WHATSAPP_TOKEN
        self.phone_number_id = phone_number_id or config.PHONE_NUMBER_ID
        version = version or config.GRAPH_API_VERSION
        self.url = f"https://graph.facebook.com/{version}/{self.phone_number_id}/messages"

    # ------------------------------------------------------------------ #
    def _post(self, payload: dict) -> dict:
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        resp = requests.post(self.url, json=payload, headers=headers, timeout=15)
        if resp.status_code >= 400:
            log.error("Erro da API do WhatsApp (%s): %s", resp.status_code, resp.text)
        resp.raise_for_status()
        return resp.json()

    # ------------------------------------------------------------------ #
    def enviar_texto(self, para: str, texto: str) -> dict:
        """Envia texto livre. Só funciona se a pessoa falou com você nas últimas 24h."""
        return self._post({
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": para,
            "type": "text",
            "text": {"preview_url": False, "body": texto},
        })

    def enviar_template(self, para: str, nome: str, idioma: str = "pt_BR",
                        parametros: list[str] | None = None) -> dict:
        """Envia um template aprovado pela Meta.

        É OBRIGATÓRIO usar template para iniciar conversa com quem não te
        mandou mensagem nas últimas 24h (é assim que o bot "chama" a pessoa primeiro).
        """
        template = {"name": nome, "language": {"code": idioma}}
        if parametros:
            template["components"] = [{
                "type": "body",
                "parameters": [{"type": "text", "text": p} for p in parametros],
            }]
        return self._post({
            "messaging_product": "whatsapp",
            "to": para,
            "type": "template",
            "template": template,
        })

    def enviar_botoes(self, para: str, texto: str, botoes: list[tuple[str, str]]) -> dict:
        """Envia até 3 botões de resposta. botoes = [(id, titulo), ...] (título até 20 caracteres)."""
        return self._post({
            "messaging_product": "whatsapp",
            "to": para,
            "type": "interactive",
            "interactive": {
                "type": "button",
                "body": {"text": texto},
                "action": {
                    "buttons": [
                        {"type": "reply", "reply": {"id": bid, "title": titulo[:20]}}
                        for bid, titulo in botoes[:3]
                    ]
                },
            },
        })

    def marcar_como_lida(self, message_id: str) -> dict:
        """Deixa os 'tiques azuis' na mensagem recebida."""
        return self._post({
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id,
        })
