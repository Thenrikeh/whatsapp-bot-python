"""Testa a conversa do bot NO TERMINAL, sem WhatsApp, sem token, sem nada.

Uso:
    python simulador.py
    python simulador.py --bot-inicia      # simula o bot mandando a 1ª mensagem

Comandos: /sair  /reset
"""
import argparse
import os

from conversa import Conversa
from sessoes import Sessoes

DB_TESTE = "simulador.db"
TELEFONE = "5500000000000"


def mostrar(respostas):
    for r in respostas:
        print("\n🤖 Bot:")
        for linha in r.splitlines():
            print("   " + linha)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bot-inicia", action="store_true")
    args = parser.parse_args()

    conversa = Conversa(Sessoes(DB_TESTE))
    print("=" * 50)
    print(" Simulador do Bot de WhatsApp  (/sair, /reset)")
    print("=" * 50)

    if args.bot_inicia:
        conversa.iniciar(TELEFONE)
        mostrar(["Olá! 👋 Aqui é da *Loja do Thiago*. Tudo bem? Como posso te chamar?"])

    while True:
        try:
            texto = input("\n🧑 Você: ")
        except (EOFError, KeyboardInterrupt):
            break
        if texto.strip() == "/sair":
            break
        if texto.strip() == "/reset":
            conversa = None
            if os.path.exists(DB_TESTE):
                os.remove(DB_TESTE)
            conversa = Conversa(Sessoes(DB_TESTE))
            print("(conversa resetada)")
            continue
        respostas = conversa.responder(TELEFONE, texto)
        if respostas:
            mostrar(respostas)
        else:
            print("   (bot em silêncio — modo atendente humano; digite 'menu' para voltar)")

    print("\nTchau! 👋")


if __name__ == "__main__":
    main()
