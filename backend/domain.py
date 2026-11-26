"""Entidades de domínio e padrões State, Command e Observer do Delivery."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Protocol
from uuid import uuid4


@dataclass
class Produto:
    id: int
    restaurante_id: int
    nome: str
    descricao: str
    preco: float
    promocional: bool = False
    disponivel: bool = True


@dataclass
class Restaurante:
    id: int
    nome: str
    categoria: str
    endereco: str
    produtos: list[Produto] = field(default_factory=list)


@dataclass
class ItemPedido:
    produto_id: int
    nome: str
    quantidade: int
    preco_unitario: float
    promocional: bool = False

    @property
    def subtotal(self) -> float:
        return self.quantidade * self.preco_unitario


class StatusPedido(str, Enum):
    RECEBIDO = "Recebido"
    EM_PREPARO = "Em preparo"
    PRONTO = "Pronto"
    EM_ENTREGA = "Em entrega"
    ENTREGUE = "Entregue"
    CANCELADO = "Cancelado"


class EstadoPedido(Protocol):
    status: StatusPedido
    def proximo(self, pedido: "Pedido") -> None: ...


class EstadoRecebido:
    status = StatusPedido.RECEBIDO
    def proximo(self, pedido: "Pedido") -> None:
        pedido.estado = EstadoEmPreparo()


class EstadoEmPreparo:
    status = StatusPedido.EM_PREPARO
    def proximo(self, pedido: "Pedido") -> None:
        pedido.estado = EstadoPronto()


class EstadoPronto:
    status = StatusPedido.PRONTO
    def proximo(self, pedido: "Pedido") -> None:
        pedido.estado = EstadoEmEntrega()


class EstadoEmEntrega:
    status = StatusPedido.EM_ENTREGA
    def proximo(self, pedido: "Pedido") -> None:
        pedido.estado = EstadoEntregue()


class EstadoEntregue:
    status = StatusPedido.ENTREGUE
    def proximo(self, pedido: "Pedido") -> None:
        raise ValueError("O pedido já foi entregue.")


class EstadoCancelado:
    status = StatusPedido.CANCELADO
    def proximo(self, pedido: "Pedido") -> None:
        raise ValueError("Pedido cancelado não pode avançar.")


@dataclass
class Pedido:
    cliente: str
    itens: list[ItemPedido]
    pagamento: str
    primeira_compra: bool = False
    id: str = field(default_factory=lambda: str(uuid4()))
    estado: EstadoPedido = field(default_factory=EstadoRecebido)
    taxa_entrega: float = 10.0
    desconto: float = 0.0

    @property
    def status(self) -> StatusPedido:
        return self.estado.status

    @property
    def subtotal(self) -> float:
        return sum(item.subtotal for item in self.itens)

    @property
    def total(self) -> float:
        valor = self.subtotal
        # Regra: itens promocionais não recebem desconto adicional.
        elegivel = sum(item.subtotal for item in self.itens if not item.promocional)
        if self.primeira_compra:
            self.desconto = elegivel * 0.10
        elif self.subtotal > 200:
            self.desconto = elegivel * 0.15
        else:
            self.desconto = 0.0
        frete = 0.0 if self.subtotal > 150 else self.taxa_entrega
        return max(0.0, valor - self.desconto) + frete

    def avancar(self) -> None:
        self.estado.proximo(self)

    def cancelar(self) -> None:
        if self.status not in (StatusPedido.RECEBIDO, StatusPedido.EM_PREPARO):
            raise ValueError("Cancelamento não permitido neste estado.")
        self.estado = EstadoCancelado()


class Observador(Protocol):
    def atualizar(self, evento: str, pedido: Pedido) -> None: ...


class EventDispatcher:
    """Observer: distribui eventos para observadores registrados."""
    def __init__(self):
        self._observadores: list[Observador] = []

    def registrar(self, observador: Observador) -> None:
        self._observadores.append(observador)

    def publicar(self, evento: str, pedido: Pedido) -> None:
        for observador in self._observadores:
            observador.atualizar(evento, pedido)


class Notificador:
    def atualizar(self, evento: str, pedido: Pedido) -> None:
        print(f"[NOTIFICAÇÃO] {evento} | Pedido {pedido.id} | Status: {pedido.status.value}")


class Comando(Protocol):
    def executar(self) -> Pedido: ...


class ComandoAvancarPedido:
    def __init__(self, pedido: Pedido):
        self.pedido = pedido

    def executar(self) -> Pedido:
        self.pedido.avancar()
        return self.pedido
