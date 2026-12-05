from .commands import (
    ConfirmarPedidoCommand,
    CancelarPedidoCommand,
    AtualizarStatusCommand
)


# =========================================================
# FACADE
# =========================================================

class DeliveryFacade:

    def __init__(
        self,
        autenticacao,
        catalogo,
        pedidos,
        entregas
    ):

        self.autenticacao = autenticacao
        self.catalogo = catalogo
        self.pedidos = pedidos
        self.entregas = entregas

    # -------------------------
    # USUÁRIOS
    # -------------------------

    def cadastrar_usuario(
        self,
        nome,
        email,
        senha
    ):

        return (
            self.autenticacao.cadastrar(
                nome,
                email,
                senha
            )
        )

    def login(
        self,
        email,
        senha
    ):

        return (
            self.autenticacao.login(
                email,
                senha
            )
        )

    # -------------------------
    # RESTAURANTES
    # -------------------------

    def cadastrar_restaurante(
        self,
        nome
    ):

        return (
            self.catalogo
            .cadastrar_restaurante(
                nome
            )
        )

    def listar_restaurantes(self):

        return (
            self.catalogo.restaurantes()
        )

    def adicionar_item(
        self,
        restaurante_id,
        nome,
        preco,
        promocional=False
    ):

        return (
            self.catalogo.adicionar_item(
                restaurante_id,
                nome,
                preco,
                promocional
            )
        )

    def cardapio(
        self,
        restaurante_id
    ):

        return (
            self.catalogo.cardapio(
                restaurante_id
            )
        )

    def buscar_restaurantes(
        self,
        texto
    ):

        return (
            self.catalogo
            .buscar_restaurantes(
                texto
            )
        )

    def buscar_produtos(
        self,
        texto
    ):

        return (
            self.catalogo
            .buscar_produtos(texto)
        )

    # -------------------------
    # PEDIDOS
    # -------------------------

    def criar_pedido(
        self,
        usuario_id,
        restaurante_id,
        itens,
        forma_pagamento,
        chave_idempotencia
    ):

        return self.pedidos.criar_pedido(
            usuario_id,
            restaurante_id,
            itens,
            forma_pagamento,
            chave_idempotencia
        )

    def confirmar_pedido(
        self,
        pedido_id
    ):

        comando = ConfirmarPedidoCommand(
            self.pedidos,
            pedido_id
        )

        return comando.executar()

    def cancelar_pedido(
        self,
        pedido_id
    ):

        comando = CancelarPedidoCommand(
            self.pedidos,
            pedido_id
        )

        return comando.executar()

    def atualizar_status(
        self,
        pedido_id,
        estado
    ):

        comando = AtualizarStatusCommand(
            self.pedidos,
            pedido_id,
            estado
        )

        return comando.executar()

    def acompanhar_pedido(
        self,
        pedido_id
    ):

        return (
            self.pedidos.acompanhar(
                pedido_id
            )
        )

    def historico(
        self,
        usuario_id
    ):

        return (
            self.pedidos.historico(
                usuario_id
            )
        )

    def avaliar(
        self,
        pedido_id,
        nota
    ):

        return self.pedidos.avaliar(
            pedido_id,
            nota
        )

    # -------------------------
    # ENTREGADORES
    # -------------------------

    def cadastrar_entregador(
        self,
        nome
    ):

        return (
            self.entregas
            .cadastrar_entregador(
                nome
            )
        )

    def listar_entregadores(self):

        return (
            self.entregas.listar()
        )

    def atribuir_entregador(
        self,
        pedido_id,
        entregador_id
    ):

        return (
            self.entregas
            .atribuir_entregador(
                pedido_id,
                entregador_id
            )
        )