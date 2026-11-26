# Delivery — Projeto acadêmico de Engenharia de Software

Backend Python com FastAPI, arquitetura monolítica modular, cliente de terminal e SQLite.

## Requisitos
- Python 3.10 ou superior

## Instalação
Na pasta raiz do projeto:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux/macOS:
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Executar o backend
Na raiz do projeto:

```bash
python -m uvicorn backend.api:app --reload
```

API: http://127.0.0.1:8000  
Documentação interativa: http://127.0.0.1:8000/docs

## Executar o cliente
Em outro terminal, na raiz:

```bash
python -m mobile.main
```

## Funcionalidades
- Listagem de restaurantes e produtos de demonstração
- Criação e consulta de pedidos
- Avanço do status do pedido
- Cancelamento permitido apenas em estados iniciais
- Simulação de aprovação de pagamento
- Cálculo de desconto e frete

## Regras de negócio demonstradas
- 10% de desconto na primeira compra (aplicado aos itens não promocionais)
- Itens promocionais não recebem desconto adicional
- Frete grátis para subtotal acima de R$ 150
- 15% de desconto para subtotal acima de R$ 200 (quando não é primeira compra)

> Nota acadêmica: pagamento, autenticação, notificações e integração com entregadores são demonstrativos. O cliente de terminal não é um aplicativo Android nativo. A API e a estrutura modular servem como base para evolução do projeto.
