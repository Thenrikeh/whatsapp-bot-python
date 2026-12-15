"""Cérebro do bot: decide o que responder com base no estado da conversa.

Não sabe nada de WhatsApp — recebe texto e devolve uma lista de respostas.
Por isso dá para testar tudo no simulador do terminal.

Fluxo:
    NOVO -> PEDIR_NOME -> MENU -> (opções) -> MENU ...
"""
from sessoes import Sessoes

MENU = (
    "O que você gostaria de fazer?\n\n"
    "1️⃣ Conhecer nossos produtos\n"
    "2️⃣ Horário de atendimento\n"
    "3️⃣ Fazer um pedido\n"
    "4️⃣ Falar com um atendente\n"
    "0️⃣ Encerrar conversa\n\n"
    "_Responda com o número da opção._"
)

PALAVRAS_MENU = {"menu", "voltar", "inicio", "início", "oi", "olá", "ola"}


class Conversa:
    def __init__(self, sessoes: Sessoes):
        self.sessoes = sessoes

    def responder(self, telefone: str, texto: str) -> list[str]:
        texto = (texto or "").strip()
        estado, dados = self.sessoes.obter(telefone)

        handler = getattr(self, f"_estado_{estado.lower()}", self._estado_novo)
        respostas, novo_estado = handler(texto, dados)

        self.sessoes.salvar(telefone, novo_estado, dados)
        return respostas

    def iniciar(self, telefone: str, nome: str | None = None) -> None:
        """Usado quando o BOT inicia a conversa (disparo). Prepara o estado."""
        _, dados = self.sessoes.obter(telefone)
        if nome:
            dados["nome"] = nome
            self.sessoes.salvar(telefone, "MENU", dados)
        else:
            self.sessoes.salvar(telefone, "PEDIR_NOME", dados)

    # ------------------------------------------------------------------ #
    # Estados
    # ------------------------------------------------------------------ #
    def _estado_novo(self, texto, dados):
        if dados.get("nome"):
            return [f"Oi de novo, {dados['nome']}! 😄", MENU], "MENU"
        return [
            "Olá! 👋 Eu sou o assistente virtual da *Loja do Thiago*.",
            "Antes de começar, como posso te chamar?",
        ], "PEDIR_NOME"

    def _estado_pedir_nome(self, texto, dados):
        if not texto or len(texto) > 40:
            return ["Desculpa, não entendi. Qual é o seu nome?"], "PEDIR_NOME"
        nome = texto.split()[0].capitalize()
        dados["nome"] = nome
        return [f"Prazer, {nome}! 🙌", MENU], "MENU"

    def _estado_menu(self, texto, dados):
        nome = dados.get("nome", "")
        opcao = texto.lower()

        if opcao in PALAVRAS_MENU:
            return [MENU], "MENU"
        if opcao == "1":
            return [
                "🛍️ *Nossos produtos:*\n"
                "• Camiseta — R$ 59,90\n"
                "• Boné — R$ 39,90\n"
                "• Caneca — R$ 29,90",
                "Digite *3* para fazer um pedido ou *menu* para voltar.",
            ], "MENU"
        if opcao == "2":
            return [
                "🕒 Atendemos de *segunda a sexta, das 9h às 18h*, "
                "e aos *sábados, das 9h às 13h*.",
                "Digite *menu* para ver as opções de novo.",
            ], "MENU"
        if opcao == "3":
            return ["Show! O que você quer pedir? (ex: _2 camisetas e 1 boné_)"], "PEDIDO_ITENS"
        if opcao == "4":
            return [
                f"Beleza, {nome}! Já avisei um atendente humano, "
                "ele vai te responder por aqui em breve. 👨‍💼",
            ], "ATENDENTE"
        if opcao in {"0", "sair", "tchau"}:
            return [f"Valeu, {nome}! Quando precisar é só mandar um *oi*. 👋"], "NOVO"

        return ["Hmm, não entendi essa opção 🤔", MENU], "MENU"

    def _estado_pedido_itens(self, texto, dados):
        if texto.lower() in PALAVRAS_MENU:
            return [MENU], "MENU"
        dados["pedido"] = texto
        return [
            f"Anotei: *{texto}*\n\nQual o endereço de entrega?",
        ], "PEDIDO_ENDERECO"

    def _estado_pedido_endereco(self, texto, dados):
        if texto.lower() in PALAVRAS_MENU:
            return [MENU], "MENU"
        dados["endereco"] = texto
        return [
            "📦 *Resumo do pedido*\n"
            f"Itens: {dados.get('pedido')}\n"
            f"Endereço: {texto}\n\n"
            "Confirma? Responda *sim* ou *não*.",
        ], "PEDIDO_CONFIRMAR"

    def _estado_pedido_confirmar(self, texto, dados):
        resp = texto.lower()
        if resp in {"sim", "s", "confirmo", "isso"}:
            # Aqui você salvaria o pedido num banco, planilha, sistema, etc.
            dados.pop("pedido", None)
            dados.pop("endereco", None)
            return [
                "✅ Pedido confirmado! Você vai receber o link de pagamento em instantes.",
                "Precisa de mais alguma coisa? Digite *menu*.",
            ], "MENU"
        if resp in {"não", "nao", "n", "cancelar"}:
            dados.pop("pedido", None)
            dados.pop("endereco", None)
            return ["Pedido cancelado. 👍", MENU], "MENU"
        return ["Responda apenas *sim* ou *não*, por favor."], "PEDIDO_CONFIRMAR"

    def _estado_atendente(self, texto, dados):
        # Enquanto está com atendente humano, o bot fica quieto.
        # Se a pessoa digitar "menu", volta pro bot.
        if texto.lower() in PALAVRAS_MENU:
            return ["Voltando para o atendimento automático 🤖", MENU], "MENU"
        return [], "ATENDENTE"
