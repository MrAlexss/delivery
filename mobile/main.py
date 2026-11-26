"""Cliente de terminal em Python que consome a API REST."""
import json
import urllib.request
import urllib.error

API = "http://127.0.0.1:8000"


def request(path, method="GET", data=None):
    headers = {"Content-Type": "application/json"}
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try: message = json.loads(exc.read().decode("utf-8"))
        except Exception: message = str(exc)
        print("Erro:", message)
    except urllib.error.URLError:
        print("Não foi possível conectar. Verifique se o backend está iniciado.")
    return None


def listar_restaurantes():
    restaurantes = request("/restaurantes")
    if not restaurantes: return
    for r in restaurantes:
        print(f"\n{r['id']} - {r['nome']} ({r['categoria']}) | {r['endereco']}")
        for p in r["produtos"]:
            promo = " [PROMOÇÃO]" if p["promocional"] else ""
            print(f"  Produto {p['id']}: {p['nome']} - R$ {p['preco']:.2f}{promo}")


def fazer_pedido():
    nome = input("Nome do cliente: ").strip()
    itens = []
    while True:
        produto = input("ID do produto (ou vazio para terminar): ").strip()
        if not produto: break
        try:
            quantidade = int(input("Quantidade: "))
            if quantidade < 1: raise ValueError
            itens.append({"produto_id": int(produto), "quantidade": quantidade})
        except ValueError:
            print("Informe IDs e quantidades válidos.")
    if not itens:
        print("Nenhum item informado."); return
    pagamento = input("Pagamento (Pix, Cartão ou Dinheiro): ").strip()
    primeira = input("É a primeira compra? (s/n): ").lower() == "s"
    resultado = request("/pedidos", "POST", {"cliente": nome, "itens": itens, "pagamento": pagamento, "primeira_compra": primeira})
    if resultado: print(json.dumps(resultado, indent=2, ensure_ascii=False))


def consultar_pedidos():
    cliente = input("Nome do cliente (vazio para listar todos): ").strip()
    path = "/pedidos" + ("?cliente=" + urllib.parse.quote(cliente) if cliente else "")
    resultado = request(path)
    if resultado: print(json.dumps(resultado, indent=2, ensure_ascii=False))


def atualizar_pedido():
    pedido_id = input("ID do pedido: ").strip()
    resultado = request(f"/pedidos/{pedido_id}/avancar", "PATCH")
    if resultado: print(json.dumps(resultado, indent=2, ensure_ascii=False))


def cancelar_pedido():
    pedido_id = input("ID do pedido: ").strip()
    resultado = request(f"/pedidos/{pedido_id}/cancelar", "POST")
    if resultado: print(json.dumps(resultado, indent=2, ensure_ascii=False))


def main():
    while True:
        print("\n=== DELIVERY ===")
        print("1 - Listar restaurantes e produtos")
        print("2 - Fazer pedido")
        print("3 - Consultar pedidos")
        print("4 - Avançar status do pedido (uso administrativo/demonstração)")
        print("5 - Cancelar pedido")
        print("0 - Sair")
        opcao = input("Opção: ").strip()
        if opcao == "1": listar_restaurantes()
        elif opcao == "2": fazer_pedido()
        elif opcao == "3": consultar_pedidos()
        elif opcao == "4": atualizar_pedido()
        elif opcao == "5": cancelar_pedido()
        elif opcao == "0": break
        else: print("Opção inválida.")

if __name__ == "__main__":
    main()
