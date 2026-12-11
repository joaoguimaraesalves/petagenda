# 🐾 PetAgenda

Sistema web de pet shop com agendamento de serviços (banho, tosa e consulta).
Projeto da disciplina **Desenvolvimento de Sistemas** — Engenharia de Software, UniCEUB.

**Autores:** João Victor Guimarães Alves e Pedro Henrique Sabino
**Professor:** Daniel Lim-Apo

---

## Tecnologias

| Camada | Tecnologia | Para quê |
|---|---|---|
| API REST | **FastAPI** (Python 3.12) | Rotas, validação e Swagger automático |
| ORM | **SQLAlchemy 2** | Mapear classes Python para tabelas |
| Banco | **PostgreSQL 16** em **Docker** | Armazenamento dos dados |
| Validação | **Pydantic** | Conferir os dados que chegam na API |
| Autenticação | **JWT** (PyJWT) + **bcrypt** | Login seguro e senha com hash |
| Testes | **pytest** + TestClient | 15 testes automatizados |
| Front-end | HTML, CSS e JavaScript puro | Tela de login e uma tela de CRUD por cadastro |

---

## Como executar

Pré-requisito: [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado e aberto.

```bash
# 1. Entrar na pasta do projeto
cd petagenda

# 2. Criar o arquivo de configuração a partir do exemplo
cp .env.example .env

# 3. Subir banco + API
docker compose up --build
```

Pronto. Acesse:

| O quê | Endereço |
|---|---|
| Sistema (tela de login) | http://localhost:8000 |
| Swagger (documentação da API) | http://localhost:8000/docs |
| ReDoc (documentação alternativa) | http://localhost:8000/redoc |

**Usuário inicial:** `admin@petagenda.com` / `admin123`
(definido no `.env`; também são criados 3 serviços de exemplo: Banho, Tosa e Consulta)

Para parar: `Ctrl + C` e depois `docker compose down`.
Para apagar também os dados do banco: `docker compose down -v`.

### Como usar o Swagger
1. Abra http://localhost:8000/docs
2. Clique em **Authorize** (cadeado)
3. Em *username* coloque o e-mail e em *password* a senha → **Authorize**
4. Agora todas as rotas podem ser testadas pelo botão **Try it out**

---

## Testes automatizados

Os testes usam um banco SQLite temporário, então **não precisam do Docker**:

```bash
pip install -r requirements.txt
pytest -v
```

Ou dentro do container, com o sistema rodando:

```bash
docker compose exec api pytest -v
```

| # | Teste | Regra |
|---|---|---|
| 1 | CPF válido e inválido | RN04 |
| 2 | Não agenda no passado | RN07 |
| 3 | Não agenda no domingo | RN08 |
| 4 | Serviço precisa terminar até 18h | RN08 |
| 5 | Detecção de horários sobrepostos | RN09 |
| 6 | Status final não muda | RN10 |
| 7 | Cancelamento com 2h de antecedência | RN11 |
| 8 | Login com sucesso e com senha errada | RN01 |
| 9 | Rota protegida sem token → 401 | RN01 |
| 10 | Senha salva como hash bcrypt | RN01 |
| 11 | CRUD completo de tutor | — |
| 12 | CPF duplicado → 409 | RN04 |
| 13 | Dois agendamentos no mesmo horário → 409 | RN09 |
| 14 | Recepcionista não cria serviço → 403 | RN03 |
| 15 | Não exclui tutor com agendamento futuro → 409 | RN12 |

Testes 1 a 7 são **unitários** (só a regra, sem banco). Testes 8 a 15 são de **integração** (chamam a API de verdade).

---

## Arquitetura

O código segue a **arquitetura limpa**: cada camada tem uma responsabilidade e as
camadas de dentro não conhecem as de fora.

```
API (rotas HTTP)  →  Aplicação (casos de uso)  →  Domínio (regras)
                              ↓
                   Infraestrutura (banco)
```

```
petagenda/
├── app/
│   ├── main.py                  # Monta a aplicação, rotas e dados iniciais
│   ├── core/                    # Configurações transversais
│   │   ├── config.py            # Lê as variáveis do .env
│   │   └── security.py          # Hash de senha (bcrypt) e token JWT
│   ├── domain/                  # REGRAS DE NEGÓCIO (não depende de nada)
│   │   ├── enums.py             # Perfil e StatusAgendamento
│   │   ├── exceptions.py        # Erros do domínio (NaoEncontrado, Conflito...)
│   │   └── regras.py            # RN04, RN07, RN08, RN09, RN10, RN11
│   ├── infrastructure/          # ACESSO AO BANCO
│   │   ├── database.py          # Conexão (engine e sessão)
│   │   ├── models.py            # Tabelas (ORM)
│   │   └── repositories.py      # Consultas ao banco
│   ├── application/             # CASOS DE USO
│   │   ├── schemas.py           # Formato de entrada/saída (Pydantic)
│   │   └── services.py          # Coordena regras + repositórios
│   ├── api/                     # CAMADA HTTP
│   │   ├── deps.py              # Usuário logado e permissão de admin
│   │   ├── error_handlers.py    # Converte exceções em respostas JSON
│   │   ├── respostas_swagger.py # Erros documentados no Swagger
│   │   └── routers/             # Um arquivo de rotas por entidade
│   └── static/                  # Front-end
│       ├── api.js               # fetch com token + tratamento de erro (usado por todas as telas)
│       ├── index.html           # Tela de login
│       └── tutores / pets / servicos / agendamentos (.html + .js)
├── tests/                       # Testes automatizados
├── Dockerfile                   # Imagem da API
├── docker-compose.yml           # Banco + API
└── .env.example                 # Modelo de configuração (copiar para .env)
```

**Caminho de uma requisição** (ex.: criar agendamento):
1. `routers/agendamentos.py` recebe o `POST /agendamentos` e exige login (`deps.py`)
2. O **Pydantic** (`schemas.py`) valida o JSON
3. `AgendamentoService.criar()` (`services.py`) calcula o horário de término
4. `regras.validar_horario_agendamento()` confere RN07 e RN08
5. `AgendamentoRepositorio.buscar_conflitos()` procura sobreposição (RN09)
6. O repositório salva no PostgreSQL e a rota devolve `201 Created`
7. Se qualquer regra falhar, uma exceção do domínio é levantada e o
   `error_handlers.py` transforma em JSON com o código HTTP certo

---

## Front-end

Cada cadastro tem uma página HTML com o formulário e um arquivo JS com as mesmas
quatro funções: `carregar()` (lista), `salvar()` (cria ou altera), `editar()`
(preenche o formulário) e `excluir()`. Todas usam a função `api()` de `api.js`,
que envia o token e mostra na tela a mensagem de erro devolvida pela API.

O cadastro de **usuários** (só admin) é feito pelo Swagger, em `/usuarios`.

---

## Modelo de dados

```
usuarios (id, nome, email UNIQUE, senha_hash, perfil)

tutores (id, nome, cpf UNIQUE, telefone, email)
   │ 1
   │ N
pets (id, nome, especie, raca, tutor_id → tutores)
   │ 1
   │ N
agendamentos (id, pet_id → pets, servico_id → servicos, inicio, fim, status, observacao)
   │ N
   │ 1
servicos (id, nome, preco, duracao_minutos)
```

---

## Endpoints

Todas as rotas (exceto o login) exigem o cabeçalho `Authorization: Bearer <token>`.

| Método | Rota | Descrição | Perfil |
|---|---|---|---|
| POST | `/auth/login` | Login, devolve o token | público |
| GET | `/auth/me` | Dados do usuário logado | todos |
| GET / POST | `/tutores` | Listar / criar tutores | todos |
| GET / PUT / DELETE | `/tutores/{id}` | Buscar / alterar / excluir | todos |
| GET | `/tutores/{id}/pets` | Pets de um tutor | todos |
| GET / POST | `/pets` | Listar / criar pets | todos |
| GET / PUT / DELETE | `/pets/{id}` | Buscar / alterar / excluir | todos |
| GET | `/servicos`, `/servicos/{id}` | Consultar serviços | todos |
| POST / PUT / DELETE | `/servicos...` | Gerenciar serviços | **admin** |
| GET / POST | `/agendamentos` | Listar / criar agendamentos | todos |
| GET / PUT / DELETE | `/agendamentos/{id}` | Buscar / remarcar / excluir | todos |
| PATCH | `/agendamentos/{id}/concluir` | Marcar como concluído | todos |
| PATCH | `/agendamentos/{id}/cancelar` | Cancelar (mín. 2h antes) | todos |
| CRUD | `/usuarios` | Gerenciar usuários | **admin** |

### Padrão de erros

Toda falha responde no mesmo formato:

```json
{ "erro": "Conflito", "mensagem": "Horário já ocupado das 10:00 às 11:00." }
```

| Código | Quando |
|---|---|
| 401 | Sem login, token inválido ou vencido |
| 403 | Logado, mas sem permissão (não é admin) |
| 404 | Registro não existe |
| 409 | Duplicado (CPF, e-mail), horário ocupado ou vínculo com agendamento futuro |
| 422 | Dados inválidos ou regra de negócio violada |
| 500 | Erro inesperado (detalhe fica só no log do servidor) |

---

## Regras de negócio implementadas

| ID | Regra | Onde está no código |
|---|---|---|
| RN01 | Acesso só com login; senha com hash | `core/security.py`, `api/deps.py` |
| RN02 | E-mail do usuário único | `UsuarioService._garantir_email_unico` |
| RN03 | Só admin gerencia serviços e usuários | `api/deps.py::somente_admin` |
| RN04 | CPF válido e único | `regras.validar_cpf`, `TutorService` |
| RN05 | Pet pertence a um tutor existente | `PetService.criar` |
| RN06 | Preço > 0 e duração de 15 a 240 min | `schemas.ServicoEntrada` |
| RN07 | Não agendar no passado | `regras.validar_horario_agendamento` |
| RN08 | Seg. a sáb., 8h às 18h | `regras.validar_horario_agendamento` |
| RN09 | Sem sobreposição de horários | `AgendamentoRepositorio.buscar_conflitos` |
| RN10 | Agendado → Concluído ou Cancelado | `regras.validar_mudanca_status` |
| RN11 | Cancelar com 2h de antecedência | `regras.validar_cancelamento` |
| RN12 | Não excluir com agendamento futuro | `AgendamentoRepositorio.tutor_tem_futuros` (e `pet_`/`servico_tem_futuros`) |

---

## Rodar sem Docker (opcional)

Com um PostgreSQL local já criado:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # ajuste DATABASE_URL se precisar
uvicorn app.main:app --reload
```
