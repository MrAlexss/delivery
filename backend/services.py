"""Serviços de aplicação, Facade e coordenação dos padrões."""
from .domain import ItemPedido, Pedido, EventDispatcher, Notificador, ComandoAvancarPedido
from .repositories import SQLiteRepository, RepositoryProxy


class DeliveryFacade:
    def __init__(self, repository=None):
        self.repository = RepositoryProxy(repository or SQLiteRepository())
        self.eventos = EventDispatcher()
        self.eventos.registrar(Notificador())
        self.repository.seed()

    def restaurantes(self):
        return self.repository.listar_restaurantes()

    def criar_pedido(self, cliente: str, itens_solicitados: list[dict], pagamento: str, primeira_compra=False):
        if not cliente.strip(): raise ValueError("Informe o nome do cliente.")
        if pagamento not in ("Pix", "Cartão", "Dinheiro"): raise ValueError("Forma de pagamento inválida.")
        if not itens_solicitados: raise ValueError("Pedido precisa conter pelo menos um item.")
        itens = []
        for solicitado in itens_solicitados:
            produto = self.repository.buscar_produto(int(solicitado["produto_id"]))
            quantidade = int(solicitado.get("quantidade", 1))
            if produto is None: raise ValueError(f"Produto {solicitado['produto_id']} indisponível.")
            if quantidade < 1: raise ValueError("Quantidade deve ser pelo menos 1.")
            itens.append(ItemPedido(produto.id, produto.nome, quantidade, produto.preco, produto.promocional))
        pedido = Pedido(cliente, itens, pagamento, bool(primeira_compra))
        total = pedido.total
        # Para esta demonstração, pagamento eletrônico é simulado como aprovado.
        self.repository.salvar_pedido(pedido)
        self.eventos.publicar("Pedido confirmado", pedido)
        return {"id": pedido.id, "cliente": pedido.cliente, "status": pedido.status.value,
                "subtotal": pedido.subtotal, "desconto": pedido.desconto, "total": total,
                "pagamento": pedido.pagamento, "itens": [item.__dict__ for item in pedido.itens]}

    def listar_pedidos(self, cliente=None):
        return self.repository.listar_pedidos(cliente)

    def obter_pedido(self, pedido_id):
        pedido = self.repository.buscar_pedido(pedido_id)
        if not pedido: raise ValueError("Pedido não encontrado.")
        return pedido

    def avancar_pedido(self, pedido_id):
        dados = self.repository.buscar_pedido(pedido_id)
        if not dados: raise ValueError("Pedido não encontrado.")
        from .domain import Pedido, ItemPedido, EstadoRecebido, EstadoEmPreparo, EstadoPronto, EstadoEmEntrega, EstadoEntregue, EstadoCancelado, StatusPedido
        estados = {StatusPedido.RECEBIDO.value: EstadoRecebido, StatusPedido.EM_PREPARO.value: EstadoEmPreparo,
                   StatusPedido.PRONTO.value: EstadoPronto, StatusPedido.EM_ENTREGA.value: EstadoEmEntrega,
                   StatusPedido.ENTREGUE.value: EstadoEntregue, StatusPedido.CANCELADO.value: EstadoCancelado}
        import json
        itens = [ItemPedido(**item) for item in json.loads(dados["itens"])]
        pedido = Pedido(dados["cliente"], itens, dados["pagamento"], bool(dados["primeira_compra"]), id=dados["id"])
        pedido.estado = estados[dados["status"]]()
        ComandoAvancarPedido(pedido).executar()
        self.repository.atualizar_pedido(pedido)
        self.eventos.publicar("Status atualizado", pedido)
        return self.repository.buscar_pedido(pedido_id)

    def cancelar_pedido(self, pedido_id):
        dados = self.repository.buscar_pedido(pedido_id)
        if not dados: raise ValueError("Pedido não encontrado.")
        from .domain import Pedido, ItemPedido, EstadoRecebido, EstadoEmPreparo, EstadoPronto, EstadoEmEntrega, EstadoEntregue, EstadoCancelado, StatusPedido
        import json
        estados = {StatusPedido.RECEBIDO.value: EstadoRecebido, StatusPedido.EM_PREPARO.value: EstadoEmPreparo,
                   StatusPedido.PRONTO.value: EstadoPronto, StatusPedido.EM_ENTREGA.value: EstadoEmEntrega,
                   StatusPedido.ENTREGUE.value: EstadoEntregue, StatusPedido.CANCELADO.value: EstadoCancelado}
        itens = [ItemPedido(**item) for item in json.loads(dados["itens"])]
        pedido = Pedido(dados["cliente"], itens, dados["pagamento"], bool(dados["primeira_compra"]), id=dados["id"])
        pedido.estado = estados[dados["status"]]()
        pedido.cancelar()
        self.repository.atualizar_pedido(pedido)
        self.eventos.publicar("Pedido cancelado", pedido)
        return self.repository.buscar_pedido(pedido_id)
