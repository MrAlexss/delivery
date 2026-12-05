from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .services import ServicoPedido
    from .states import EstadoPedido


# =========================================================
# COMMAND
# =========================================================

class Command(ABC):

    @abstractmethod
    def executar(self):
        pass


class ConfirmarPedidoCommand(Command):

    def __init__(
        self,
        servico: "ServicoPedido",
        pedido_id: str
    ):

        self.servico = servico
        self.pedido_id = pedido_id

    def executar(self):

        return self.servico.confirmar(
            self.pedido_id
        )


class CancelarPedidoCommand(Command):

    def __init__(
        self,
        servico: "ServicoPedido",
        pedido_id: str
    ):

        self.servico = servico
        self.pedido_id = pedido_id

    def executar(self):

        return self.servico.cancelar(
            self.pedido_id
        )


class AtualizarStatusCommand(Command):

    def __init__(
        self,
        servico: "ServicoPedido",
        pedido_id: str,
        estado: "EstadoPedido"
    ):

        self.servico = servico
        self.pedido_id = pedido_id
        self.estado = estado

    def executar(self):

        return (
            self.servico
            .atualizar_estado(
                self.pedido_id,
                self.estado
            )
        )