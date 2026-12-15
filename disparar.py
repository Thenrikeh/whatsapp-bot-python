"""Dispara a primeira mensagem para uma lista de contatos.

Uso:
    python disparar.py contatos.csv
    python disparar.py contatos.csv --template boas_vindas --idioma pt_BR

O CSV deve ter as colunas: telefone,nome
(telefone com DDI + DDD, só números. Ex: 5511999999999)

Quando a pessoa responder, o app.py (webhook) continua a conversa.
"""
import argparse
import csv
import time

from conversa import Conversa
from sessoes import Sessoes
from whatsapp_api import WhatsAppAPI


def main():
    parser = argparse.ArgumentParser(description="Dispara mensagens iniciais via WhatsApp")
    parser.add_argument("csv", help="Arquivo CSV com colunas telefone,nome")
    parser.add_argument("--template", default="hello_world",
                        help="Nome do template aprovado na Meta (padrão: hello_world)")
    parser.add_argument("--idioma", default=None, help="Código do idioma (ex: pt_BR)")
    parser.add_argument("--com-nome", action="store_true",
                        help="Passa o nome do contato como parâmetro {{1}} do template")
    parser.add_argument("--intervalo", type=float, default=1.0,
                        help="Segundos entre cada envio (evita bloqueio)")
    args = parser.parse_args()

    idioma = args.idioma or ("en_US" if args.template == "hello_world" else "pt_BR")
    whatsapp = WhatsAppAPI()
    conversa = Conversa(Sessoes())

    with open(args.csv, newline="", encoding="utf-8") as f:
        contatos = list(csv.DictReader(f))

    print(f"Enviando para {len(contatos)} contato(s)...\n")
    ok = falhas = 0
    for c in contatos:
        telefone = "".join(ch for ch in c["telefone"] if ch.isdigit())
        nome = (c.get("nome") or "").strip() or None
        params = [nome] if args.com_nome and nome else None
        try:
            whatsapp.enviar_template(telefone, args.template, idioma, params)
            conversa.iniciar(telefone, nome)
            print(f"  ✅ {telefone} ({nome or '-'})")
            ok += 1
        except Exception as e:
            print(f"  ❌ {telefone}: {e}")
            falhas += 1
        time.sleep(args.intervalo)

    print(f"\nFinalizado: {ok} enviados, {falhas} falhas.")


if __name__ == "__main__":
    main()
