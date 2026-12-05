from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .domain import Pedido


# =========================================================
# STATE
# =========================================================

class EstadoPedido(ABC):

    nome: str

    @abstractmethod
    def pode_mudar_para(
        self,
        novo_estado: EstadoPedido
    ) -> bool:
        pass

    def mudar_estado(
        self,
        pedido: Pedido,
        novo_estado: EstadoPedido
    ):

        if not self.pode_mudar_para(
            novo_estado
        ):
            raise ValueError(
                f"Transição inválida: "
                f"{self.nome} -> "
                f"{novo_estado.nome}"
            )

        pedido.estado = novo_estado


class AguardandoPagamento(EstadoPedido):

    nome = "AGUARDANDO_PAGAMENTO"

    def pode_mudar_para(self, novo_estado):

        return isinstance(
            novo_estado,
            (Confirmado, Cancelado)
        )


class Confirmado(EstadoPedido):

    nome = "CONFIRMADO"

    def pode_mudar_para(self, novo_estado):

        return isinstance(
            novo_estado,
            (EmPreparo, Cancelado)
        )


class EmPreparo(EstadoPedido):

    nome = "EM_PREPARO"

    def pode_mudar_para(self, novo_estado):

        return isinstance(
            novo_estado,
            (
                ProntoParaRetirada,
                Cancelado
            )
        )


class ProntoParaRetirada(EstadoPedido):

    nome = "PRONTO_PARA_RETIRADA"

    def pode_mudar_para(self, novo_estado):

        return isinstance(
            novo_estado,
            SaiuParaEntrega
        )


class SaiuParaEntrega(EstadoPedido):

    nome = "SAIU_PARA_ENTREGA"

    def pode_mudar_para(self, novo_estado):

        return isinstance(
            novo_estado,
            Entregue
        )


class Entregue(EstadoPedido):

    nome = "ENTREGUE"

    def pode_mudar_para(self, novo_estado):

        return False


class Cancelado(EstadoPedido):

    nome = "CANCELADO"

    def pode_mudar_para(self, novo_estado):

        return False