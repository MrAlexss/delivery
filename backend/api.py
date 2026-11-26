"""API REST FastAPI do sistema de delivery."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .services import DeliveryFacade

app = FastAPI(title="Delivery API", version="1.0.0", description="API acadêmica de delivery")
facade = DeliveryFacade()

class ItemSolicitado(BaseModel):
    produto_id: int
    quantidade: int = Field(default=1, ge=1)

class PedidoSolicitado(BaseModel):
    cliente: str = Field(min_length=1)
    itens: list[ItemSolicitado]
    pagamento: str
    primeira_compra: bool = False

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/restaurantes")
def listar_restaurantes():
    return [{"id": r.id, "nome": r.nome, "categoria": r.categoria, "endereco": r.endereco,
             "produtos": [p.__dict__ for p in r.produtos]} for r in facade.restaurantes()]

@app.post("/pedidos", status_code=201)
def criar_pedido(payload: PedidoSolicitado):
    try:
        return facade.criar_pedido(payload.cliente, [i.model_dump() for i in payload.itens], payload.pagamento, payload.primeira_compra)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/pedidos")
def listar_pedidos(cliente: str | None = None):
    return facade.listar_pedidos(cliente)

@app.get("/pedidos/{pedido_id}")
def obter_pedido(pedido_id: str):
    pedido = facade.obter_pedido(pedido_id)
    return pedido

@app.patch("/pedidos/{pedido_id}/avancar")
def avancar_pedido(pedido_id: str):
    try: return facade.avancar_pedido(pedido_id)
    except ValueError as exc: raise HTTPException(status_code=400, detail=str(exc))

@app.post("/pedidos/{pedido_id}/cancelar")
def cancelar_pedido(pedido_id: str):
    try: return facade.cancelar_pedido(pedido_id)
    except ValueError as exc: raise HTTPException(status_code=400, detail=str(exc))
