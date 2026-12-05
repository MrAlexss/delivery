from decimal import Decimal

from fastapi import (
    FastAPI,
    Header,
    HTTPException
)

from pydantic import BaseModel


from .repositories import (
    RepositorioUsuarioMemoria,
    RepositorioCatalogoMemoria,
    RepositorioPedidoMemoria,
    RepositorioEntregadorMemoria,
    RepositoryProxy
)

from .services import (
    ServicoAutenticacao,
    ServicoCatalogo,
    ServicoPreco,
    ServicoPedido,
    ServicoEntrega
)

from .observers import (
    GatewayNotificacaoConsole,
    ObservadorNotificacao
)

from .facade import DeliveryFacade

from .states import (
    EmPreparo,
    ProntoParaRetirada,
    SaiuParaEntrega,
    Entregue
)


# =========================================================
# FASTAPI
# =========================================================

app = FastAPI(
    title="API Delivery"
)


# =========================================================
# DTOs
# =========================================================

class CadastroUsuarioIn(BaseModel):
    nome: str
    email: str
    senha: str


class LoginIn(BaseModel):
    email: str
    senha: str


class RestauranteIn(BaseModel):
    nome: str


class ProdutoIn(BaseModel):
    nome: str
    preco: Decimal
    promocional: bool = False


class ItemPedidoIn(BaseModel):
    item_id: str
    quantidade: int


class PedidoIn(BaseModel):
    usuario_id: str
    restaurante_id: str
    itens: list[ItemPedidoIn]
    forma_pagamento: str


class StatusIn(BaseModel):
    status: str


class AvaliacaoIn(BaseModel):
    nota: int


class EntregadorIn(BaseModel):
    nome: str


# =========================================================
# REPOSITORIES REAIS
# =========================================================

usuario_repository_real = (
    RepositorioUsuarioMemoria()
)

catalogo_repository_real = (
    RepositorioCatalogoMemoria()
)

pedido_repository_real = (
    RepositorioPedidoMemoria()
)

entregador_repository_real = (
    RepositorioEntregadorMemoria()
)


# =========================================================
# PROXIES
# =========================================================

usuario_repository = RepositoryProxy(
    usuario_repository_real
)

catalogo_repository = RepositoryProxy(
    catalogo_repository_real
)

pedido_repository = RepositoryProxy(
    pedido_repository_real
)

entregador_repository = RepositoryProxy(
    entregador_repository_real
)


# =========================================================
# OBSERVER
# =========================================================

gateway = GatewayNotificacaoConsole()

observador = ObservadorNotificacao(
    gateway
)


# =========================================================
# SERVICES
# =========================================================

autenticacao_service = (
    ServicoAutenticacao(
        usuario_repository,
        usuario_repository
    )
)

catalogo_service = (
    ServicoCatalogo(
        catalogo_repository,
        catalogo_repository
    )
)

preco_service = ServicoPreco()

pedido_service = ServicoPedido(
    leitor_pedido=pedido_repository,
    escritor_pedido=pedido_repository,
    leitor_usuario=usuario_repository,
    escritor_usuario=usuario_repository,
    catalogo=catalogo_repository,
    preco=preco_service,
    observador=observador
)

entrega_service = ServicoEntrega(
    entregadores=entregador_repository,
    leitor_pedido=pedido_repository,
    escritor_pedido=pedido_repository
)


# =========================================================
# FACADE
# =========================================================

facade = DeliveryFacade(
    autenticacao_service,
    catalogo_service,
    pedido_service,
    entrega_service
)


# =========================================================
# FUNÇÕES DE SERIALIZAÇÃO
# =========================================================

def restaurante_saida(
    restaurante
):

    return {
        "id": restaurante.id,
        "nome": restaurante.nome
    }


def item_saida(item):

    return {
        "id": item.id,
        "restaurante_id":
            item.restaurante_id,
        "nome": item.nome,
        "preco": item.preco,
        "promocional":
            item.promocional
    }


def pedido_saida(pedido):

    return {
        "id": pedido.id,

        "usuario_id":
            pedido.usuario_id,

        "restaurante_id":
            pedido.restaurante_id,

        "forma_pagamento":
            pedido.forma_pagamento,

        "status":
            pedido.estado.nome,

        "entregador_id":
            pedido.entregador_id,

        "avaliacao":
            pedido.avaliacao,

        "subtotal":
            pedido.resumo_preco.subtotal,

        "desconto":
            pedido.resumo_preco.desconto,

        "frete":
            pedido.resumo_preco.frete,

        "total":
            pedido.resumo_preco.total
    }


# =========================================================
# USUÁRIOS
# =========================================================

@app.post("/usuarios")
def cadastrar_usuario(
    dados: CadastroUsuarioIn
):

    try:

        usuario = (
            facade.cadastrar_usuario(
                dados.nome,
                dados.email,
                dados.senha
            )
        )

        return {
            "id": usuario.id,
            "nome": usuario.nome,
            "email": usuario.email
        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


@app.post("/login")
def login(
    dados: LoginIn
):

    try:

        token = facade.login(
            dados.email,
            dados.senha
        )

        return {
            "token": token
        }

    except ValueError as erro:

        raise HTTPException(
            status_code=401,
            detail=str(erro)
        )


# =========================================================
# RESTAURANTES
# =========================================================

@app.post("/restaurantes")
def cadastrar_restaurante(
    dados: RestauranteIn
):

    restaurante = (
        facade.cadastrar_restaurante(
            dados.nome
        )
    )

    return restaurante_saida(
        restaurante
    )


@app.get("/restaurantes")
def listar_restaurantes():

    return [
        restaurante_saida(r)

        for r in (
            facade.listar_restaurantes()
        )
    ]


@app.post(
    "/restaurantes/{restaurante_id}/cardapio"
)
def cadastrar_produto(
    restaurante_id: str,
    dados: ProdutoIn
):

    item = facade.adicionar_item(
        restaurante_id,
        dados.nome,
        dados.preco,
        dados.promocional
    )

    return item_saida(item)


@app.get(
    "/restaurantes/{restaurante_id}/cardapio"
)
def consultar_cardapio(
    restaurante_id: str
):

    return [
        item_saida(item)

        for item in (
            facade.cardapio(
                restaurante_id
            )
        )
    ]


# =========================================================
# BUSCAS
# =========================================================

@app.get(
    "/busca/restaurantes"
)
def buscar_restaurantes(
    q: str
):

    return [
        restaurante_saida(r)

        for r in (
            facade.buscar_restaurantes(
                q
            )
        )
    ]


@app.get(
    "/busca/produtos"
)
def buscar_produtos(
    q: str
):

    return [
        item_saida(item)

        for item in (
            facade.buscar_produtos(q)
        )
    ]


# =========================================================
# PEDIDOS
# =========================================================

@app.post("/pedidos")
def criar_pedido(
    dados: PedidoIn,

    x_idempotency_key: str = Header(
        alias="X-Idempotency-Key"
    )
):

    try:

        itens = [
            (
                item.item_id,
                item.quantidade
            )

            for item in dados.itens
        ]

        pedido = facade.criar_pedido(
            dados.usuario_id,
            dados.restaurante_id,
            itens,
            dados.forma_pagamento,
            x_idempotency_key
        )

        return pedido_saida(
            pedido
        )

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


@app.post(
    "/pedidos/{pedido_id}/confirmar"
)
def confirmar_pedido(
    pedido_id: str
):

    try:

        pedido = (
            facade.confirmar_pedido(
                pedido_id
            )
        )

        return pedido_saida(
            pedido
        )

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


@app.post(
    "/pedidos/{pedido_id}/cancelar"
)
def cancelar_pedido(
    pedido_id: str
):

    try:

        pedido = (
            facade.cancelar_pedido(
                pedido_id
            )
        )

        return pedido_saida(
            pedido
        )

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


# =========================================================
# STATUS
# =========================================================

ESTADOS = {

    "EM_PREPARO":
        EmPreparo,

    "PRONTO_PARA_RETIRADA":
        ProntoParaRetirada,

    "SAIU_PARA_ENTREGA":
        SaiuParaEntrega,

    "ENTREGUE":
        Entregue
}


@app.patch(
    "/pedidos/{pedido_id}/status"
)
def atualizar_status(
    pedido_id: str,
    dados: StatusIn
):

    classe_estado = ESTADOS.get(
        dados.status
    )

    if classe_estado is None:

        raise HTTPException(
            status_code=400,
            detail="Status inválido."
        )

    try:

        pedido = (
            facade.atualizar_status(
                pedido_id,
                classe_estado()
            )
        )

        return pedido_saida(
            pedido
        )

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


@app.get(
    "/pedidos/{pedido_id}"
)
def acompanhar_pedido(
    pedido_id: str
):

    try:

        pedido = (
            facade.acompanhar_pedido(
                pedido_id
            )
        )

        return pedido_saida(
            pedido
        )

    except ValueError as erro:

        raise HTTPException(
            status_code=404,
            detail=str(erro)
        )


# =========================================================
# HISTÓRICO
# =========================================================

@app.get(
    "/usuarios/{usuario_id}/pedidos"
)
def historico(
    usuario_id: str
):

    return [
        pedido_saida(pedido)

        for pedido in (
            facade.historico(
                usuario_id
            )
        )
    ]


# =========================================================
# AVALIAÇÃO
# =========================================================

@app.post(
    "/pedidos/{pedido_id}/avaliacao"
)
def avaliar(
    pedido_id: str,
    dados: AvaliacaoIn
):

    try:

        pedido = facade.avaliar(
            pedido_id,
            dados.nota
        )

        return pedido_saida(
            pedido
        )

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


# =========================================================
# ENTREGADORES
# =========================================================

@app.post("/entregadores")
def cadastrar_entregador(
    dados: EntregadorIn
):

    entregador = (
        facade.cadastrar_entregador(
            dados.nome
        )
    )

    return {
        "id": entregador.id,
        "nome": entregador.nome,
        "disponivel":
            entregador.disponivel
    }


@app.get("/entregadores")
def listar_entregadores():

    return [
        {
            "id": e.id,
            "nome": e.nome,
            "disponivel":
                e.disponivel
        }

        for e in (
            facade.listar_entregadores()
        )
    ]


@app.post(
    "/pedidos/{pedido_id}/entregador/"
    "{entregador_id}"
)
def atribuir_entregador(
    pedido_id: str,
    entregador_id: str
):

    try:

        pedido = (
            facade.atribuir_entregador(
                pedido_id,
                entregador_id
            )
        )

        return pedido_saida(
            pedido
        )

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )