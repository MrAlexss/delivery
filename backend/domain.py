from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .states import EstadoPedido
    from .observers import ObservadorPedido


# =========================================================
# ENTIDADES DO DOMÍNIO
# =========================================================

@dataclass
class Usuario:
    id: str
    nome: str
    email: str
    senha_hash: str
    quantidade_compras: int = 0


@dataclass
class Restaurante:
    id: str
    nome: str


@dataclass
class ItemCardapio:
    id: str
    restaurante_id: str
    nome: str
    preco: Decimal
    promocional: bool = False


@dataclass
class Entregador:
    id: str
    nome: str
    disponivel: bool = True


@dataclass
class ItemPedido:
    item_id: str
    nome: str
    preco_unitario: Decimal
    quantidade: int
    promocional: bool = False

    def subtotal(self) -> Decimal:
        return self.preco_unitario * self.quantidade


@dataclass
class ResumoPreco:
    subtotal: Decimal
    desconto: Decimal
    frete: Decimal
    total: Decimal


@dataclass
class Pedido:
    id: str
    usuario_id: str
    restaurante_id: str

    itens: list[ItemPedido]

    forma_pagamento: str

    resumo_preco: ResumoPreco

    chave_idempotencia: str

    entregador_id: str | None = None
    avaliacao: int | None = None

    estado: EstadoPedido | None = None

    observadores: list[ObservadorPedido] = field(
        default_factory=list,
        repr=False
    )

    def __post_init__(self):

        # Import local para evitar dependência circular
        if self.estado is None:
            from .states import AguardandoPagamento

            self.estado = AguardandoPagamento()

    def adicionar_observador(self, observador):

        if observador not in self.observadores:
            self.observadores.append(observador)

    def notificar(self, evento: str):

        for observador in self.observadores:

            try:
                observador.atualizar(
                    self,
                    evento
                )

            except Exception:
                # Uma falha na notificação não pode
                # impedir o processamento do pedido.
                pass

    def mudar_estado(self, novo_estado):

        estado_anterior = self.estado.nome

        self.estado.mudar_estado(
            self,
            novo_estado
        )

        self.notificar(
            f"{estado_anterior} -> "
            f"{novo_estado.nome}"
        )