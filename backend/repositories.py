"""Persistência SQLite com Repository e Proxy."""
import json
import sqlite3
from pathlib import Path
from typing import Optional
from .domain import ItemPedido, Pedido, Restaurante, Produto, StatusPedido

DB_PATH = Path(__file__).resolve().parent / "delivery.db"


class SQLiteRepository:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._inicializar()

    def _conectar(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _inicializar(self):
        with self._conectar() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS restaurantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL,
                categoria TEXT NOT NULL, endereco TEXT NOT NULL)""")
            conn.execute("""CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT, restaurante_id INTEGER NOT NULL,
                nome TEXT NOT NULL, descricao TEXT NOT NULL, preco REAL NOT NULL,
                promocional INTEGER NOT NULL DEFAULT 0, disponivel INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY(restaurante_id) REFERENCES restaurantes(id))""")
            conn.execute("""CREATE TABLE IF NOT EXISTS pedidos (
                id TEXT PRIMARY KEY, cliente TEXT NOT NULL, itens TEXT NOT NULL,
                pagamento TEXT NOT NULL, status TEXT NOT NULL, primeira_compra INTEGER NOT NULL,
                subtotal REAL NOT NULL, desconto REAL NOT NULL, total REAL NOT NULL)""")

    def listar_restaurantes(self) -> list[Restaurante]:
        with self._conectar() as conn:
            rows = conn.execute("SELECT * FROM restaurantes ORDER BY nome").fetchall()
            restaurantes = []
            for row in rows:
                produtos = conn.execute("SELECT * FROM produtos WHERE restaurante_id=? AND disponivel=1", (row["id"],)).fetchall()
                restaurantes.append(Restaurante(row["id"], row["nome"], row["categoria"], row["endereco"], [
                    Produto(p["id"], p["restaurante_id"], p["nome"], p["descricao"], p["preco"], bool(p["promocional"]), bool(p["disponivel"])) for p in produtos
                ]))
            return restaurantes

    def buscar_produto(self, produto_id: int) -> Optional[Produto]:
        with self._conectar() as conn:
            row = conn.execute("SELECT * FROM produtos WHERE id=? AND disponivel=1", (produto_id,)).fetchone()
            if not row: return None
            return Produto(row["id"], row["restaurante_id"], row["nome"], row["descricao"], row["preco"], bool(row["promocional"]), bool(row["disponivel"]))

    def salvar_pedido(self, pedido: Pedido) -> None:
        itens_json = json.dumps([item.__dict__ for item in pedido.itens], ensure_ascii=False)
        with self._conectar() as conn:
            conn.execute("INSERT INTO pedidos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                pedido.id, pedido.cliente, itens_json, pedido.pagamento, pedido.status.value,
                int(pedido.primeira_compra), pedido.subtotal, pedido.desconto, pedido.total))

    def atualizar_pedido(self, pedido: Pedido) -> None:
        with self._conectar() as conn:
            conn.execute("UPDATE pedidos SET status=?, desconto=?, total=? WHERE id=?", (pedido.status.value, pedido.desconto, pedido.total, pedido.id))

    def listar_pedidos(self, cliente: Optional[str] = None):
        with self._conectar() as conn:
            if cliente:
                rows = conn.execute("SELECT * FROM pedidos WHERE cliente=? ORDER BY rowid DESC", (cliente,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM pedidos ORDER BY rowid DESC").fetchall()
            return [dict(row) for row in rows]

    def buscar_pedido(self, pedido_id: str):
        with self._conectar() as conn:
            row = conn.execute("SELECT * FROM pedidos WHERE id=?", (pedido_id,)).fetchone()
            return dict(row) if row else None

    def seed(self):
        """Inclui dados demonstrativos apenas se ainda não houver restaurantes."""
        with self._conectar() as conn:
            if conn.execute("SELECT COUNT(*) FROM restaurantes").fetchone()[0]: return
            restaurantes = [
                ("Cantina da Praça", "Brasileira", "Rua Central, 100"),
                ("Pizzaria Bella", "Pizza", "Av. Principal, 250"),
            ]
            conn.executemany("INSERT INTO restaurantes(nome,categoria,endereco) VALUES(?,?,?)", restaurantes)
            produtos = [
                (1, "Prato feito", "Arroz, feijão, carne e salada", 25.0, 0),
                (1, "Suco natural", "Suco de laranja 300 ml", 8.0, 0),
                (1, "Sobremesa do dia", "Sobremesa em promoção", 10.0, 1),
                (2, "Pizza muçarela", "Pizza tamanho família", 65.0, 0),
                (2, "Pizza calabresa", "Pizza tamanho família", 70.0, 0),
            ]
            conn.executemany("INSERT INTO produtos(restaurante_id,nome,descricao,preco,promocional) VALUES(?,?,?,?,?)", produtos)


class RepositoryProxy:
    """Proxy de acesso: delega operações ao repositório concreto."""
    def __init__(self, repository: SQLiteRepository):
        self._repository = repository

    def __getattr__(self, name):
        return getattr(self._repository, name)
