from __future__ import annotations

import time
from typing import Protocol

from .domain import (
    Usuario,
    Restaurante,
    ItemCardapio,
    Pedido,
    Entregador
)


# =========================================================
# INTERFACES DOS REPOSITORIES
# Interface Segregation
# =========================================================

class LeitorUsuario(Protocol):

    def buscar_por_id(
        self,
        usuario_id: str
    ) -> Usuario | None:
        ...

    def buscar_por_email(
        self,
        email: str
    ) -> Usuario | None:
        ...


class EscritorUsuario(Protocol):

    def salvar(
        self,
        usuario: Usuario
    ) -> None:
        ...


class LeitorCatalogo(Protocol):

    def listar_restaurantes(self):
        ...

    def buscar_restaurantes(
        self,
        texto: str
    ):
        ...

    def buscar_produtos(
        self,
        texto: str
    ):
        ...

    def listar_cardapio(
        self,
        restaurante_id: str
    ):
        ...

    def buscar_item(
        self,
        item_id: str
    ):
        ...


class EscritorCatalogo(Protocol):

    def salvar_restaurante(
        self,
        restaurante: Restaurante
    ):
        ...

    def salvar_item(
        self,
        item: ItemCardapio
    ):
        ...


class LeitorPedido(Protocol):

    def buscar(
        self,
        pedido_id: str
    ):
        ...

    def listar_por_usuario(
        self,
        usuario_id: str
    ):
        ...

    def buscar_por_idempotencia(
        self,
        chave: str
    ):
        ...


class EscritorPedido(Protocol):

    def salvar(
        self,
        pedido: Pedido
    ):
        ...


class RepositorioEntregador(Protocol):

    def buscar(
        self,
        entregador_id: str
    ):
        ...

    def listar(self):
        ...

    def salvar(
        self,
        entregador: Entregador
    ):
        ...


# =========================================================
# REPOSITÓRIO DE USUÁRIOS EM MEMÓRIA
# =========================================================

class RepositorioUsuarioMemoria:

    def __init__(self):

        self.usuarios = {}

    def salvar(self, usuario):

        self.usuarios[
            usuario.id
        ] = usuario

    def buscar_por_id(
        self,
        usuario_id
    ):

        return self.usuarios.get(
            usuario_id
        )

    def buscar_por_email(
        self,
        email
    ):

        for usuario in (
            self.usuarios.values()
        ):

            if usuario.email == email:
                return usuario

        return None


# =========================================================
# REPOSITÓRIO DE CATÁLOGO
# =========================================================

class RepositorioCatalogoMemoria:

    def __init__(self):

        self.restaurantes = {}
        self.itens = {}

    def salvar_restaurante(
        self,
        restaurante
    ):

        self.restaurantes[
            restaurante.id
        ] = restaurante

    def salvar_item(self, item):

        self.itens[item.id] = item

    def listar_restaurantes(self):

        return list(
            self.restaurantes.values()
        )

    def listar_cardapio(
        self,
        restaurante_id
    ):

        return [
            item
            for item
            in self.itens.values()

            if item.restaurante_id
            == restaurante_id
        ]

    def buscar_item(
        self,
        item_id
    ):

        return self.itens.get(
            item_id
        )

    def buscar_restaurantes(
        self,
        texto
    ):

        texto = texto.lower()

        return [
            restaurante

            for restaurante
            in self.restaurantes.values()

            if texto
            in restaurante.nome.lower()
        ]

    def buscar_produtos(
        self,
        texto
    ):

        texto = texto.lower()

        return [
            item

            for item
            in self.itens.values()

            if texto in item.nome.lower()
        ]


# =========================================================
# REPOSITÓRIO DE PEDIDOS
# =========================================================

class RepositorioPedidoMemoria:

    def __init__(self):

        self.pedidos = {}

    def salvar(self, pedido):

        self.pedidos[
            pedido.id
        ] = pedido

    def buscar(
        self,
        pedido_id
    ):

        return self.pedidos.get(
            pedido_id
        )

    def listar_por_usuario(
        self,
        usuario_id
    ):

        return [
            pedido

            for pedido
            in self.pedidos.values()

            if pedido.usuario_id
            == usuario_id
        ]

    def buscar_por_idempotencia(
        self,
        chave
    ):

        for pedido in (
            self.pedidos.values()
        ):

            if (
                pedido.chave_idempotencia
                == chave
            ):
                return pedido

        return None


# =========================================================
# REPOSITÓRIO DE ENTREGADORES
# =========================================================

class RepositorioEntregadorMemoria:

    def __init__(self):

        self.entregadores = {}

    def salvar(
        self,
        entregador
    ):

        self.entregadores[
            entregador.id
        ] = entregador

    def buscar(
        self,
        entregador_id
    ):

        return self.entregadores.get(
            entregador_id
        )

    def listar(self):

        return list(
            self.entregadores.values()
        )


# =========================================================
# PROXY
# =========================================================

class RepositoryProxy:

    def __init__(
        self,
        repository,
        tentativas=3
    ):

        self._repository = repository
        self._tentativas = tentativas

    def __getattr__(self, metodo):

        atributo = getattr(
            self._repository,
            metodo
        )

        if not callable(atributo):
            return atributo

        def executar(
            *args,
            **kwargs
        ):

            ultimo_erro = None

            for tentativa in range(
                self._tentativas
            ):

                try:

                    print(
                        "[Repository Proxy] "
                        f"Executando: {metodo}"
                    )

                    return atributo(
                        *args,
                        **kwargs
                    )

                except ConnectionError as erro:

                    ultimo_erro = erro

                    time.sleep(
                        0.1 *
                        (tentativa + 1)
                    )

            raise ultimo_erro

        return executar