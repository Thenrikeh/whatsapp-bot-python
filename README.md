# 🤖 Bot de WhatsApp em Python

Bot que **manda mensagem** para as pessoas e **continua conversando** com elas pelo WhatsApp,
usando a **API oficial do WhatsApp (Cloud API da Meta)**. Como é a API oficial, o número não corre risco de ban.

## Estrutura

| Arquivo | O que faz |
|---|---|
| `app.py` | Servidor (Flask) que recebe as mensagens do WhatsApp e responde |
| `conversa.py` | **Cérebro do bot**: fluxo da conversa (menu, pedido, atendente…) |
| `whatsapp_api.py` | Envia mensagens (texto, template, botões) para a API da Meta |
| `sessoes.py` | Guarda em SQLite em que ponto da conversa cada pessoa está |
| `disparar.py` | Manda a 1ª mensagem para uma lista de contatos (CSV) |
| `simulador.py` | **Testa o bot no terminal, sem WhatsApp** |

## 1. Instalação

```bash
cd whatsapp_bot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Testar SEM WhatsApp (dá pra fazer agora)

```bash
python simulador.py               # você puxa assunto
python simulador.py --bot-inicia  # o bot puxa assunto
```

Assim vocês testam toda a conversa sem token nenhum. Para mudar o que o bot fala, edite `conversa.py`.

## 3. Colocar no WhatsApp de verdade

1. Crie uma conta em <https://developers.facebook.com>, crie um **App** do tipo *Business* e adicione o produto **WhatsApp**.
2. Em **WhatsApp > Configuração da API** a Meta te dá **de graça**:
   - um **número de teste**,
   - um **token temporário** (vale 24h),
   - o **Phone number ID**.
   - Lá também dá para cadastrar até 5 números (o seu, por exemplo) que podem receber mensagens nos testes.
3. Copie `.env.example` para `.env` e preencha.
4. Rode o servidor:
   ```bash
   python app.py
   ```
5. A Meta precisa acessar o seu servidor pela internet. Para testar no PC, use o [ngrok](https://ngrok.com):
   ```bash
   ngrok http 5000
   ```
6. No painel da Meta, em **WhatsApp > Configuração > Webhook**:
   - **URL de callback:** `https://SEU-ENDERECO.ngrok-free.app/webhook`
   - **Token de verificação:** o mesmo `WHATSAPP_VERIFY_TOKEN` do `.env`
   - Clique em verificar e **assine o campo `messages`**.
7. Mande um "oi" do seu celular para o número de teste: o bot responde. 🎉

## 4. Fazer o bot mandar a primeira mensagem

> [!IMPORTANT]
> Pela regra do WhatsApp, o bot **só pode iniciar uma conversa usando um _template_ aprovado pela Meta**.
> Depois que a pessoa responde, abre uma janela de 24h em que o bot pode mandar o que quiser.
> O template `hello_world` já vem aprovado em toda conta e serve para testar.

**Para uma lista de contatos:**
```bash
python disparar.py contatos_exemplo.csv
python disparar.py contatos.csv --template meu_template --idioma pt_BR --com-nome
```

**Para uma pessoa só (com o `app.py` rodando):**
```bash
curl -X POST http://localhost:5000/enviar \
  -H "Content-Type: application/json" \
  -d '{"telefone": "5511999999999", "nome": "Maria"}'
```

Quando a pessoa responder, o `app.py` continua a conversa automaticamente.

## 5. Para produção

- Gere um **token permanente** (Business Manager > Usuários do sistema).
- Hospede o `app.py` num servidor com HTTPS (Railway, Render, VPS…) e use `gunicorn app:app`.
- Preencha `WHATSAPP_APP_SECRET` para validar que as requisições vêm mesmo da Meta.
- Crie seus templates em **WhatsApp Manager > Modelos de mensagem** (ex: "Olá {{1}}, tudo bem? Aqui é da Loja do Thiago…").
