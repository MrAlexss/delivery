# Sistema de Delivery em Python

Este projeto implementa um **sistema de entrega de refeições (delivery)** utilizando Python, com separação entre aplicativo Android e back-end.

A solução foi estruturada com base na arquitetura **Model-View-Controller (MVC)** e utiliza os padrões de projeto **Observer, State, Command, Proxy, Repository e Facade**.

Também foram aplicados, sempre que possível, princípios do **SOLID**, especialmente:

- **SRP — Single Responsibility Principle**
- **ISP — Interface Segregation Principle**
- **DIP — Dependency Inversion Principle**

O aplicativo Android foi pensado para utilizar **Kivy**, enquanto o back-end utiliza **FastAPI** e disponibiliza uma API REST.

> Observação: o acesso real ao MySQL não foi implementado. Para fins acadêmicos e de demonstração, os dados são armazenados em memória. A arquitetura foi preparada para permitir a substituição futura dos repositórios em memória por repositórios MySQL.

---

## 1. Objetivo do projeto

O objetivo é representar um sistema de delivery capaz de:

- cadastrar e autenticar usuários;
- cadastrar restaurantes;
- cadastrar e consultar cardápios;
- buscar restaurantes e produtos;
- montar pedidos;
- calcular preços, descontos e frete;
- escolher forma de pagamento;
- confirmar pedidos;
- atualizar e acompanhar o status dos pedidos;
- gerenciar entregadores;
- cancelar pedidos;
- enviar notificações;
- consultar histórico;
- avaliar pedidos.

---

## 2. Arquitetura geral

A aplicação foi organizada da seguinte forma:

```text
APLICATIVO ANDROID
┌───────────────────────────────┐
│ View - Kivy                   │
│        ↓                      │
│ Controller                    │
│        ↓                      │
│ Cliente da API                │
└───────────────┬───────────────┘
                │ HTTP/HTTPS
                ↓
BACK-END
┌───────────────────────────────┐
│ FastAPI                       │
│        ↓                      │
│ Facade                        │
│        ↓                      │
│ Services / Model              │
│        ↓                      │
│ Command                       │
│        ↓                      │
│ Pedido                        │
│ ├── State                     │
│ └── Observer                  │
│        ↓                      │
│ Repository Proxy              │
│        ↓                      │
│ Repository                    │
│        ↓                      │
│ MySQL                         │
│ (implementação futura)        │
└───────────────────────────────┘
```

---

## 3. Estrutura de pastas

```text
delivery/
│
├── backend/
│   ├── __init__.py
│   ├── domain.py
│   ├── states.py
│   ├── observers.py
│   ├── commands.py
│   ├── repositories.py
│   ├── services.py
│   ├── facade.py
│   └── api.py
│
└── mobile/
    └── main.py
```

### Responsabilidade de cada arquivo

| Arquivo | Responsabilidade |
|---|---|
| `domain.py` | Entidades principais do sistema |
| `states.py` | Implementação do padrão State |
| `observers.py` | Implementação do padrão Observer |
| `commands.py` | Implementação do padrão Command |
| `repositories.py` | Interfaces de repositórios, implementações em memória e Proxy |
| `services.py` | Regras de negócio e serviços do domínio |
| `facade.py` | Interface simplificada para acesso aos serviços |
| `api.py` | Endpoints REST utilizando FastAPI |
| `mobile/main.py` | View, Controller e cliente da API para o aplicativo Kivy |

---

## 4. Arquitetura MVC

O projeto utiliza a arquitetura **Model-View-Controller**.

### Model

O Model contém os dados e as regras de negócio.

Exemplos:

- usuários;
- restaurantes;
- cardápios;
- pedidos;
- entregadores;
- cálculo de preço;
- descontos;
- frete;
- estados do pedido;
- regras de cancelamento;
- avaliação.

No projeto, o Model está principalmente no back-end.

### View

A View representa a interface exibida ao usuário.

No projeto, a View é implementada com **Kivy**.

Exemplos:

- tela de restaurantes;
- tela de cardápio;
- carrinho;
- acompanhamento do pedido;
- mensagens de erro e sucesso.

### Controller

O Controller recebe as ações executadas pelo usuário e coordena a comunicação com a API.

Exemplo:

```text
Usuário clica em "Restaurantes"
        ↓
View
        ↓
Controller
        ↓
API
        ↓
Model
```

---

## 5. Padrões de projeto utilizados

### 5.1 Observer

O padrão **Observer** é utilizado para notificar interessados quando ocorre uma alteração no pedido.

Exemplo:

```text
Pedido muda de status
        ↓
Observer
        ↓
Notificação para o cliente
```

No código:

- `ObservadorPedido`
- `ObservadorNotificacao`
- `GatewayNotificacao`

Uma falha no sistema de notificações não impede o processamento do pedido.

### 5.2 State

O padrão **State** controla os diferentes estados de um pedido e as transições permitidas.

Estados implementados:

```text
AGUARDANDO_PAGAMENTO
        ↓
CONFIRMADO
        ↓
EM_PREPARO
        ↓
PRONTO_PARA_RETIRADA
        ↓
SAIU_PARA_ENTREGA
        ↓
ENTREGUE
```

Também existe o estado `CANCELADO`.

O padrão impede transições inválidas. Por exemplo, `CONFIRMADO → EM_PREPARO` é permitido, enquanto `ENTREGUE → EM_PREPARO` não é.

### 5.3 Command

O padrão **Command** encapsula ações importantes em objetos.

Commands implementados:

- `ConfirmarPedidoCommand`
- `CancelarPedidoCommand`
- `AtualizarStatusCommand`

Fluxo:

```text
Facade
   ↓
Command
   ↓
Service
   ↓
Pedido
```

### 5.4 Proxy

O padrão **Proxy** é utilizado no acesso aos repositórios.

```text
Service
   ↓
RepositoryProxy
   ↓
Repository
   ↓
Banco de dados
```

O Proxy pode ser utilizado para registrar acessos, controlar tentativas, tratar falhas de conexão, implementar cache, controlar acesso e adicionar monitoramento.

### 5.5 Repository

O padrão **Repository** separa as regras de negócio da tecnologia usada para persistir os dados.

No protótipo atual são utilizados:

- `RepositorioUsuarioMemoria`
- `RepositorioCatalogoMemoria`
- `RepositorioPedidoMemoria`
- `RepositorioEntregadorMemoria`

No futuro, podem ser substituídos por versões MySQL sem alterar as regras de negócio.

### 5.6 Facade

O padrão **Facade** fornece uma interface simplificada para acesso aos diferentes serviços.

A classe principal é `DeliveryFacade`.

Ela centraliza operações como cadastro, login, catálogo, pedidos, status, avaliação e entregadores.

```text
API
 ↓
DeliveryFacade
 ↓
Services
 ↓
Domain
```

---

## 6. Princípios SOLID utilizados

### Single Responsibility Principle — SRP

Cada classe possui uma responsabilidade principal.

```text
ServicoPreco
→ calcula preço, desconto e frete

ServicoCatalogo
→ gerencia restaurantes e produtos

ServicoPedido
→ gerencia pedidos

ServicoEntrega
→ gerencia entregadores

ServicoAutenticacao
→ gerencia cadastro e login
```

### Interface Segregation Principle — ISP

Foram criadas interfaces menores e específicas, como:

```text
LeitorUsuario
EscritorUsuario
LeitorPedido
EscritorPedido
LeitorCatalogo
EscritorCatalogo
```

Assim, um serviço que precisa apenas consultar dados não precisa depender de métodos de escrita que não utiliza.

### Dependency Inversion Principle — DIP

Os serviços dependem de abstrações, e não de implementações concretas.

```text
ServicoPedido
      ↓
LeitorPedido / EscritorPedido
      ↓
RepositoryProxy
      ↓
RepositorioPedidoMemoria
```

Posteriormente, `RepositorioPedidoMemoria` pode ser substituído por `RepositorioPedidoMySQL` sem alterar o serviço.

---

## 7. Regras de negócio

### Regra 1 — Primeira compra

O cliente recebe **10% de desconto** na primeira compra.

### Regra 2 — Produtos promocionais

Produtos já marcados como promocionais não recebem descontos adicionais.

### Regra 3 — Frete grátis

Pedidos com subtotal superior a **R$ 150,00** recebem frete grátis.

### Regra 4 — Compras acima de R$ 200

Pedidos com subtotal superior a **R$ 200,00** recebem **15% de desconto** sobre os itens elegíveis.

### Acúmulo adotado no protótipo

Como o requisito informa apenas que produtos promocionais não acumulam desconto, o protótipo permite que o desconto de **10% da primeira compra** e o desconto de **15% para pedidos acima de R$ 200** sejam acumulados sobre itens não promocionais.

Essa regra pode ser alterada em `ServicoPreco`.

---

## 8. Requisitos funcionais

O projeto contempla:

- cadastro e login de usuários;
- cadastro de restaurantes e cardápios;
- busca de restaurantes e produtos;
- montagem do pedido;
- cálculo do valor total;
- aplicação de descontos e promoções;
- escolha da forma de pagamento;
- confirmação do pedido;
- atualização do status do pedido;
- acompanhamento do pedido;
- gerenciamento da entrega;
- cancelamento do pedido;
- notificações;
- histórico de pedidos;
- avaliação do pedido.

---

## 9. Requisitos não funcionais

### Desempenho

Restaurantes e cardápios devem ser carregados em até **3 segundos**. Em produção, isso exigiria cache, índices no banco, paginação, testes de desempenho e monitoramento.

### Disponibilidade

O sistema deve possuir disponibilidade mínima de **99%**. Uma solução real precisaria de múltiplas instâncias da API, balanceamento de carga, health checks, redundância e monitoramento.

### Escalabilidade

O sistema deverá suportar até **10.000 usuários simultâneos**. Isso exige escalabilidade horizontal, cache, pool de conexões e testes de carga.

### Segurança

As senhas não são armazenadas em texto puro. O protótipo utiliza **hash + salt**. Em produção também seriam necessários HTTPS, autenticação/autorização robusta e proteção das informações de pagamento.

### Idempotência

Para impedir a criação duplicada de pedidos, o sistema utiliza uma `X-Idempotency-Key`.

Em produção, essa chave também deveria possuir uma restrição `UNIQUE` no banco de dados.

### Recuperação de falhas

O `RepositoryProxy` possui tentativas automáticas quando ocorre uma falha de conexão. Falhas de notificação não interrompem operações importantes do pedido.

### Tempo de confirmação

A confirmação do pedido deve ocorrer em até **5 segundos após o pagamento**. Esse requisito precisa ser validado com testes de integração e desempenho.

---

## 10. Formas de pagamento

O protótipo aceita:

```text
pix
cartao
dinheiro
```

O sistema não processa pagamentos reais. Em produção seria necessário integrar um gateway de pagamento.

---

## 11. Principais endpoints da API

### Usuários

```text
POST /usuarios
POST /login
```

### Restaurantes

```text
POST /restaurantes
GET  /restaurantes
```

### Cardápio

```text
POST /restaurantes/{restaurante_id}/cardapio
GET  /restaurantes/{restaurante_id}/cardapio
```

### Busca

```text
GET /busca/restaurantes?q=texto
GET /busca/produtos?q=texto
```

### Pedidos

```text
POST  /pedidos
POST  /pedidos/{pedido_id}/confirmar
POST  /pedidos/{pedido_id}/cancelar
GET   /pedidos/{pedido_id}
PATCH /pedidos/{pedido_id}/status
```

### Histórico

```text
GET /usuarios/{usuario_id}/pedidos
```

### Avaliação

```text
POST /pedidos/{pedido_id}/avaliacao
```

### Entregadores

```text
POST /entregadores
GET  /entregadores
POST /pedidos/{pedido_id}/entregador/{entregador_id}
```

---

## 12. Exemplo de criação de pedido

```http
POST /pedidos
X-Idempotency-Key: pedido-123456
Content-Type: application/json
```

```json
{
  "usuario_id": "123",
  "restaurante_id": "456",
  "itens": [
    {
      "item_id": "789",
      "quantidade": 2
    }
  ],
  "forma_pagamento": "pix"
}
```

---

## 13. Dependências

O projeto utiliza principalmente:

```text
fastapi
uvicorn
pydantic
kivy
requests
```

Instalação:

```bash
pip install fastapi uvicorn pydantic kivy requests
```

É recomendável criar um ambiente virtual:

```bash
python -m venv .venv
```

No Windows:

```bash
.venv\Scripts\activate
```

No Linux/macOS:

```bash
source .venv/bin/activate
```

---

## 14. Executando o back-end

A partir da pasta raiz do projeto:

```bash
uvicorn backend.api:app --reload
```

Por padrão, o servidor estará disponível em:

```text
http://127.0.0.1:8000
```

A documentação interativa do FastAPI poderá ser acessada em:

```text
http://127.0.0.1:8000/docs
```

---

## 15. Executando o aplicativo Kivy

No arquivo `mobile/main.py`, configure a URL do back-end.

Durante o desenvolvimento local:

```python
api = DeliveryAPI(
    "http://127.0.0.1:8000"
)
```

Para executar a interface em ambiente desktop:

```bash
python mobile/main.py
```

> Em um celular Android real, `127.0.0.1` representa o próprio celular, e não o computador onde o servidor está executando. Nesse caso, deve ser utilizado um endereço de servidor acessível pela rede ou uma URL pública via HTTPS.

---

## 16. Android

O Kivy pode ser empacotado para Android utilizando ferramentas como **Buildozer** e **python-for-android**.

Em um projeto real ainda seria necessário configurar:

- permissões de rede;
- URL HTTPS da API;
- ícone;
- nome do aplicativo;
- versão;
- assinatura;
- arquivo `buildozer.spec`.

---

## 17. Banco de dados MySQL

A implementação do MySQL não faz parte deste protótipo.

Atualmente:

```text
RepositoryProxy
       ↓
RepositorioPedidoMemoria
```

Posteriormente:

```text
RepositoryProxy
       ↓
RepositorioPedidoMySQL
       ↓
MySQL
```

A camada de serviços continuará dependendo das interfaces `LeitorPedido` e `EscritorPedido`, e não diretamente do MySQL.

---

## 18. Segurança e limitações do protótipo

Este projeto possui finalidade acadêmica e algumas partes foram propositalmente simplificadas.

### Autenticação

O `login()` atualmente devolve um token aleatório para demonstrar a existência da autenticação. Esse token ainda não é persistido, validado ou utilizado para autorização dos endpoints.

Em produção seria necessário utilizar, por exemplo:

- JWT ou sessões;
- expiração de token;
- refresh token;
- autorização baseada em perfis.

### Pagamentos

O sistema registra a forma de pagamento, mas não executa transações financeiras reais.

### Persistência

Os dados são perdidos quando a aplicação é encerrada, pois os repositórios atuais utilizam memória.

### Concorrência

A idempotência demonstrada no código deve ser reforçada no banco de dados real por meio de restrições e transações.

### Disponibilidade e 10.000 usuários

Esses requisitos não podem ser garantidos apenas pela estrutura do código. Dependem de infraestrutura, banco de dados, cache, balanceamento, monitoramento e testes de carga.

---

## 19. Fluxo de confirmação de um pedido

```text
Cliente
   ↓
View
   ↓
Controller
   ↓
API
   ↓
Facade
   ↓
ConfirmarPedidoCommand
   ↓
ServicoPedido
   ↓
Pedido
   ↓
State
AGUARDANDO_PAGAMENTO
        ↓
    CONFIRMADO
        ↓
Observer
        ↓
Notificação
        ↓
Repository Proxy
        ↓
Repository
```

Esse fluxo demonstra a integração entre MVC e os padrões de projeto utilizados.

---

## 20. Resumo dos padrões

| Padrão | Utilização |
|---|---|
| MVC | Organização geral da aplicação |
| Observer | Notificações de alterações no pedido |
| State | Controle do ciclo de vida do pedido |
| Command | Encapsulamento das operações |
| Proxy | Intermediação no acesso ao Repository |
| Repository | Abstração da persistência |
| Facade | Interface simplificada para os serviços |
| SRP | Separação de responsabilidades |
| ISP | Interfaces pequenas e específicas |
| DIP | Dependência de abstrações |

---

## 21. Possíveis evoluções

O sistema pode ser evoluído com:

- integração real com MySQL;
- autenticação JWT;
- API real de pagamentos;
- RabbitMQ ou Kafka para eventos;
- Redis para cache;
- rastreamento por GPS;
- cálculo de distância e frete;
- geolocalização;
- cupons cadastráveis;
- painel administrativo;
- perfis separados de cliente, restaurante e entregador;
- testes automatizados;
- Docker;
- pipeline CI/CD;
- logs estruturados;
- métricas e observabilidade;
- microsserviços caso o crescimento do sistema justifique essa complexidade.

---

## 22. Conclusão

O projeto demonstra como um sistema de delivery pode combinar uma arquitetura **MVC** com padrões de projeto comportamentais e estruturais.

A aplicação mantém separadas:

```text
Interface
Controle
Regras de negócio
Persistência
```

Essa separação facilita manutenção, testes, evolução, reutilização, troca de tecnologias, redução do acoplamento e divisão do trabalho entre desenvolvedores.

O uso conjunto de **MVC, Observer, State, Command, Proxy, Repository e Facade**, associado aos princípios **SRP, ISP e DIP**, cria uma base organizada e extensível para a evolução do sistema.
