from __future__ import annotations

from typing import Protocol, TYPE_CHECKING

if TYPE_CHECKING:
    from .domain import Pedido


# =========================================================
# OBSERVER
# =========================================================

class ObservadorPedido(Protocol):

    def atualizar(
        self,
        pedido: Pedido,
        evento: str
    ) -> None:
        ...


class GatewayNotificacao(Protocol):

    def enviar(
        self,
        usuario_id: str,
        mensagem: str
    ) -> None:
        ...


# Implementação simples para testes
class GatewayNotificacaoConsole:

    def enviar(
        self,
        usuario_id,
        mensagem
    ):

        print(
            f"[NOTIFICAÇÃO]"
            f"[Usuário {usuario_id}] "
            f"{mensagem}"
        )


class ObservadorNotificacao:

    def __init__(
        self,
        gateway: GatewayNotificacao
    ):

        self.gateway = gateway

    def atualizar(
        self,
        pedido,
        evento
    ):

        self.gateway.enviar(
            pedido.usuario_id,
            f"Pedido {pedido.id}: "
            f"{evento}"
        )