# Sistema Bancário API

API de estudo para cadastrar e listar clientes Pessoa Física (PF) e Pessoa Jurídica (PJ), registrar saques e consultar extratos. O projeto usa Flask, SQLAlchemy, Pydantic, SQLite e pytest e segue a divisão MVC do módulo 8 da Rocketseat.

## Como executar localmente

1. Abra a pasta `Sistema-Bancario-API` no Git Bash do Windows.
2. Com Python 3.12 e `uv` disponíveis, crie e ative o ambiente e instale as dependências:

   ```bash
   uv venv --python 3.12 --seed
   source .venv/Scripts/activate
   python --version
   python -m pip install -r requirements-dev.txt
   ```

   Se o comando `python` já estiver usando a versão 3.12, você também pode criar o ambiente com `python -m venv .venv`. No PowerShell, ative com `.\.venv\Scripts\Activate.ps1`. No Linux ou macOS, use `source .venv/bin/activate`.

3. Prepare o SQLite e inicie o servidor:

   ```bash
   python init_db.py
   python run.py
   ```

   `init_db.py` executa `init/schema.sql` e `init/seed.sql`. O primeiro mantém o esquema fornecido de `pessoa_fisica` e acrescenta `pessoa_juridica` e `saques`. O segundo adiciona um cliente fictício de cada tipo caso os IDs de demonstração estejam livres. O `database.db` inicial acompanha o projeto. A aplicação garante a presença das tabelas na inicialização.

4. Em outro terminal, confira o servidor rodando em `http://127.0.0.1:3000`:

   ```bash
   curl -i http://127.0.0.1:3000/health
   curl -i http://127.0.0.1:3000/clientes/pf
   ```

## Rotas e regras

| Método | URL | Resultado |
| --- | --- | --- |
| `POST` | `/clientes/pf` ou `/clientes/pj` | Cadastra um cliente e retorna `201`. |
| `GET` | `/clientes/pf` ou `/clientes/pj` | Lista os clientes do tipo informado. |
| `POST` | `/clientes/<tipo>/<id>/saques` | Registra um saque e retorna o novo saldo. |
| `GET` | `/clientes/<tipo>/<id>/extrato` | Mostra saldo, limite por saque e histórico mais recente primeiro. |

Os IDs são separados por tipo de cliente. O limite por operação é **R$ 1.000,00 para PF** e **R$ 5.000,00 para PJ**, sujeito ao saldo disponível. Saldo e histórico são atualizados na mesma transação. Os valores da API são devolvidos como texto com duas casas decimais. As operações usam `Decimal` e o histórico de saques é gravado em centavos. A coluna `saldo REAL` segue o esquema fornecido.

Para cadastrar, envie `celular`, `email` e `categoria`, mais `nome_completo`, `idade` e `renda_mensal` para PF ou `razao_social`, `cnpj` (14 dígitos) e `faturamento_mensal` para PJ. `saldo` é opcional e começa em zero por padrão. Para sacar, envie `{"valor": "125.50"}`. Use `Content-Type: application/json` nos `POST`s.

Os erros são devolvidos em JSON. O código `400` indica corpo ausente ou malformado, `404` indica tipo ou cliente não encontrado, `422` indica dados inválidos, limite ultrapassado ou saldo insuficiente, e `409` indica uma alteração simultânea do saldo.

## Testes com pytest

Com a `.venv` ativa, rode a suíte:

```bash
python -m pytest -v
```

Os controllers são testados com mocks. Os testes de integração usam bancos SQLite temporários para conferir as rotas, os limites diferentes, a gravação do extrato e a persistência ao reabrir a aplicação. Isso preserva os dados de demonstração do projeto.

## Como o código está dividido

- `src/main/` registra o Blueprint e monta as dependências no composer.
- `src/views/` adapta a requisição, usa os validadores e entrega uma resposta HTTP.
- `src/controllers/` coordena cadastro, listagem, saque e extrato.
- `src/models/clientes.py` define a interface `Cliente` e as regras de PF e PJ.
- `src/models/sqlite/` contém as entidades, a conexão e o repositório.
- `src/validators/` e `src/error_types/` concentram validação e erros.

## Testar no VS Code sem Postman

1. Abra `Sistema-Bancario-API` no VS Code e selecione `.venv/Scripts/python.exe` em **Python: Select Interpreter**. No Linux ou macOS, selecione `.venv/bin/python`.
2. Deixe `python run.py` rodando no terminal integrado com a `.venv` ativa.
3. Instale a extensão [REST Client (`humao.rest-client`)](https://marketplace.visualstudio.com/items?itemName=humao.rest-client) e abra `requests.http`.
4. Clique em **Send Request** acima de cada cadastro antes dos saques e extratos. O arquivo usa os IDs retornados pelos cadastros. O saque de R$ 1.500,25 deve falhar para PF e funcionar para PJ com saldo suficiente.

## Publicar no Render

1. Publique esta pasta em um repositório próprio no GitHub, incluindo `database.db` com os dados fictícios de demonstração. Para conferir o que vai subir, use `git status` antes do commit.
2. No painel do Render, escolha **New → Web Service**, conecte o repositório e selecione a branch de deploy. Configure o serviço Python assim:

   | Campo | Valor |
   | --- | --- |
   | Build Command | `pip install -r requirements-render.txt` |
   | Start Command | `gunicorn --workers 1 --bind 0.0.0.0:$PORT run:app` |
   | Health Check Path | `/health` |

   O arquivo `.python-version` seleciona o Python 3.12 no Render. Após o deploy, teste `/health` na URL do serviço. [Guia de Flask no Render](https://render.com/docs/deploy-flask) · [Versão do Python](https://render.com/docs/python-version)

3. Para manter as alterações do SQLite entre reinícios e deploys, adicione um disco persistente a um serviço compatível, monte em `/var/data` e configure `DATABASE_PATH=/var/data/database.db`. Use este **Start Command**, que só copia o banco inicial se o disco ainda não tiver uma cópia:

   ```bash
   if [ ! -f "$DATABASE_PATH" ]; then cp database.db "$DATABASE_PATH" || exit 1; fi
   exec gunicorn --workers 1 --bind "0.0.0.0:$PORT" run:app
   ```

   Sem disco persistente, o serviço pode demonstrar a API a partir do banco versionado, e cadastros e saques feitos no Render são descartados em reinícios ou novos deploys. Use somente dados fictícios nessa demonstração pública. [Discos persistentes](https://render.com/docs/disks)
