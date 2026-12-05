from __future__ import annotations

import hashlib
import secrets

from decimal import Decimal
from uuid import uuid4

from .domain import (
    Usuario,
    Restaurante,
    ItemCardapio,
    Entregador,
    ItemPedido,
    ResumoPreco,
    Pedido
)

from .repositories import (
    LeitorUsuario,
    EscritorUsuario,
    LeitorCatalogo,
    EscritorCatalogo,
    LeitorPedido,
    EscritorPedido,
    RepositorioEntregador
)

from .states import (
    Confirmado,
    Cancelado,
    Entregue
)

from .observers import (
    ObservadorPedido
)


# =========================================================
# SEGURANÇA DE SENHA
# =========================================================

class PasswordHasher:

    @staticmethod
    def criar_hash(
        senha: str
    ) -> str:

        salt = secrets.token_bytes(16)

        senha_hash = hashlib.scrypt(
            senha.encode(),
            salt=salt,
            n=2**14,
            r=8,
            p=1
        )

        return (
            salt.hex()
            + ":"
            + senha_hash.hex()
        )

    @staticmethod
    def verificar(
        senha: str,
        armazenada: str
    ) -> bool:

        salt_hex, hash_hex = (
            armazenada.split(":")
        )

        salt = bytes.fromhex(
            salt_hex
        )

        hash_calculado = (
            hashlib.scrypt(
                senha.encode(),
                salt=salt,
                n=2**14,
                r=8,
                p=1
            )
        )

        return secrets.compare_digest(
            hash_calculado.hex(),
            hash_hex
        )


# =========================================================
# AUTENTICAÇÃO
# =========================================================

class ServicoAutenticacao:

    def __init__(
        self,
        leitor: LeitorUsuario,
        escritor: EscritorUsuario
    ):

        self.leitor = leitor
        self.escritor = escritor

    def cadastrar(
        self,
        nome,
        email,
        senha
    ):

        if self.leitor.buscar_por_email(
            email
        ):
            raise ValueError(
                "E-mail já cadastrado."
            )

        usuario = Usuario(
            id=str(uuid4()),
            nome=nome,
            email=email,
            senha_hash=(
                PasswordHasher
                .criar_hash(senha)
            )
        )

        self.escritor.salvar(
            usuario
        )

        return usuario

    def login(
        self,
        email,
        senha
    ):

        usuario = (
            self.leitor
            .buscar_por_email(email)
        )

        if usuario is None:

            raise ValueError(
                "Usuário não encontrado."
            )

        if not PasswordHasher.verificar(
            senha,
            usuario.senha_hash
        ):

            raise ValueError(
                "Senha inválida."
            )

        return secrets.token_urlsafe(
            32
        )


# =========================================================
# CATÁLOGO
# =========================================================

class ServicoCatalogo:

    def __init__(
        self,
        leitor: LeitorCatalogo,
        escritor: EscritorCatalogo
    ):

        self.leitor = leitor
        self.escritor = escritor

    def cadastrar_restaurante(
        self,
        nome
    ):

        restaurante = Restaurante(
            id=str(uuid4()),
            nome=nome
        )

        self.escritor.salvar_restaurante(
            restaurante
        )

        return restaurante

    def adicionar_item(
        self,
        restaurante_id,
        nome,
        preco,
        promocional=False
    ):

        item = ItemCardapio(
            id=str(uuid4()),
            restaurante_id=(
                restaurante_id
            ),
            nome=nome,
            preco=Decimal(
                str(preco)
            ),
            promocional=promocional
        )

        self.escritor.salvar_item(
            item
        )

        return item

    def restaurantes(self):

        return (
            self.leitor
            .listar_restaurantes()
        )

    def cardapio(
        self,
        restaurante_id
    ):

        return (
            self.leitor
            .listar_cardapio(
                restaurante_id
            )
        )

    def buscar_restaurantes(
        self,
        texto
    ):

        return (
            self.leitor
            .buscar_restaurantes(
                texto
            )
        )

    def buscar_produtos(
        self,
        texto
    ):

        return (
            self.leitor
            .buscar_produtos(texto)
        )


# =========================================================
# REGRAS DE PREÇO
# =========================================================

class ServicoPreco:

    FRETE_NORMAL = Decimal(
        "12.00"
    )

    def calcular(
        self,
        itens,
        primeira_compra
    ):

        subtotal = sum(
            (
                item.subtotal()
                for item in itens
            ),
            Decimal("0")
        )

        # Produtos promocionais não recebem
        # descontos adicionais.
        valor_elegivel = sum(
            (
                item.subtotal()

                for item in itens

                if not item.promocional
            ),
            Decimal("0")
        )

        desconto = Decimal("0")

        # 10% na primeira compra
        if primeira_compra:

            desconto += (
                valor_elegivel
                * Decimal("0.10")
            )

        # 15% em compras acima de R$ 200
        if subtotal > Decimal("200"):

            desconto += (
                valor_elegivel
                * Decimal("0.15")
            )

        # Frete grátis acima de R$ 150
        if subtotal > Decimal("150"):

            frete = Decimal("0")

        else:

            frete = (
                self.FRETE_NORMAL
            )

        total = (
            subtotal
            - desconto
            + frete
        )

        return ResumoPreco(
            subtotal=subtotal,
            desconto=desconto,
            frete=frete,
            total=total
        )


# =========================================================
# PEDIDOS
# =========================================================

class ServicoPedido:

    FORMAS_PAGAMENTO = {
        "pix",
        "cartao",
        "dinheiro"
    }

    def __init__(
        self,
        leitor_pedido: LeitorPedido,
        escritor_pedido: EscritorPedido,
        leitor_usuario: LeitorUsuario,
        escritor_usuario: EscritorUsuario,
        catalogo: LeitorCatalogo,
        preco: ServicoPreco,
        observador: ObservadorPedido
    ):

        self.leitor_pedido = leitor_pedido
        self.escritor_pedido = escritor_pedido

        self.leitor_usuario = leitor_usuario
        self.escritor_usuario = escritor_usuario

        self.catalogo = catalogo

        self.preco = preco
        self.observador = observador

    def criar_pedido(
        self,
        usuario_id,
        restaurante_id,
        itens_solicitados,
        forma_pagamento,
        chave_idempotencia
    ):

        # Evita pedidos duplicados
        existente = (
            self.leitor_pedido
            .buscar_por_idempotencia(
                chave_idempotencia
            )
        )

        if existente:
            return existente

        usuario = (
            self.leitor_usuario
            .buscar_por_id(
                usuario_id
            )
        )

        if usuario is None:

            raise ValueError(
                "Usuário não encontrado."
            )

        if forma_pagamento not in (
            self.FORMAS_PAGAMENTO
        ):

            raise ValueError(
                "Forma de pagamento inválida."
            )

        if not itens_solicitados:

            raise ValueError(
                "O pedido não possui itens."
            )

        itens = []

        for (
            item_id,
            quantidade
        ) in itens_solicitados:

            if quantidade <= 0:

                raise ValueError(
                    "Quantidade inválida."
                )

            produto = (
                self.catalogo
                .buscar_item(item_id)
            )

            if produto is None:

                raise ValueError(
                    "Produto inexistente."
                )

            if (
                produto.restaurante_id
                != restaurante_id
            ):

                raise ValueError(
                    "Produto pertence a "
                    "outro restaurante."
                )

            itens.append(
                ItemPedido(
                    item_id=produto.id,
                    nome=produto.nome,
                    preco_unitario=(
                        produto.preco
                    ),
                    quantidade=quantidade,
                    promocional=(
                        produto.promocional
                    )
                )
            )

        resumo = self.preco.calcular(
            itens,
            primeira_compra=(
                usuario.quantidade_compras
                == 0
            )
        )

        pedido = Pedido(
            id=str(uuid4()),
            usuario_id=usuario_id,
            restaurante_id=(
                restaurante_id
            ),
            itens=itens,
            forma_pagamento=(
                forma_pagamento
            ),
            resumo_preco=resumo,
            chave_idempotencia=(
                chave_idempotencia
            )
        )

        pedido.adicionar_observador(
            self.observador
        )

        self.escritor_pedido.salvar(
            pedido
        )

        return pedido

    def confirmar(
        self,
        pedido_id
    ):

        pedido = self._buscar(
            pedido_id
        )

        pedido.mudar_estado(
            Confirmado()
        )

        usuario = (
            self.leitor_usuario
            .buscar_por_id(
                pedido.usuario_id
            )
        )

        usuario.quantidade_compras += 1

        self.escritor_usuario.salvar(
            usuario
        )

        self.escritor_pedido.salvar(
            pedido
        )

        return pedido

    def atualizar_estado(
        self,
        pedido_id,
        novo_estado
    ):

        pedido = self._buscar(
            pedido_id
        )

        pedido.mudar_estado(
            novo_estado
        )

        self.escritor_pedido.salvar(
            pedido
        )

        return pedido

    def cancelar(
        self,
        pedido_id
    ):

        pedido = self._buscar(
            pedido_id
        )

        pedido.mudar_estado(
            Cancelado()
        )

        self.escritor_pedido.salvar(
            pedido
        )

        return pedido

    def acompanhar(
        self,
        pedido_id
    ):

        return self._buscar(
            pedido_id
        )

    def historico(
        self,
        usuario_id
    ):

        return (
            self.leitor_pedido
            .listar_por_usuario(
                usuario_id
            )
        )

    def avaliar(
        self,
        pedido_id,
        nota
    ):

        if nota < 1 or nota > 5:

            raise ValueError(
                "A nota deve estar "
                "entre 1 e 5."
            )

        pedido = self._buscar(
            pedido_id
        )

        if not isinstance(
            pedido.estado,
            Entregue
        ):

            raise ValueError(
                "Somente pedidos entregues "
                "podem ser avaliados."
            )

        pedido.avaliacao = nota

        self.escritor_pedido.salvar(
            pedido
        )

        return pedido

    def _buscar(
        self,
        pedido_id
    ):

        pedido = (
            self.leitor_pedido
            .buscar(pedido_id)
        )

        if pedido is None:

            raise ValueError(
                "Pedido não encontrado."
            )

        pedido.adicionar_observador(
            self.observador
        )

        return pedido


# =========================================================
# ENTREGADORES
# =========================================================

class ServicoEntrega:

    def __init__(
        self,
        entregadores: RepositorioEntregador,
        leitor_pedido: LeitorPedido,
        escritor_pedido: EscritorPedido
    ):

        self.entregadores = entregadores
        self.leitor_pedido = leitor_pedido
        self.escritor_pedido = escritor_pedido

    def cadastrar_entregador(
        self,
        nome
    ):

        entregador = Entregador(
            id=str(uuid4()),
            nome=nome
        )

        self.entregadores.salvar(
            entregador
        )

        return entregador

    def listar(self):

        return (
            self.entregadores.listar()
        )

    def atribuir_entregador(
        self,
        pedido_id,
        entregador_id
    ):

        pedido = (
            self.leitor_pedido
            .buscar(pedido_id)
        )

        if pedido is None:

            raise ValueError(
                "Pedido não encontrado."
            )

        entregador = (
            self.entregadores
            .buscar(entregador_id)
        )

        if entregador is None:

            raise ValueError(
                "Entregador não encontrado."
            )

        if not entregador.disponivel:

            raise ValueError(
                "Entregador indisponível."
            )

        pedido.entregador_id = (
            entregador.id
        )

        entregador.disponivel = False

        self.entregadores.salvar(
            entregador
        )

        self.escritor_pedido.salvar(
            pedido
        )

        return pedido    