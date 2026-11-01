Tudo o que roda em Docker no projeto: qual arquivo usar em cada situação, o que cada imagem tem, o que é montado, quando é preciso rebuild e como é a produção em Docker.

## Os arquivos compose

| Arquivo | Para quê | Como subir |
|---|---|---|
| `compose.yaml` + `compose.override.yaml` | **dev**, o padrão do dia a dia | `docker compose up --build -d` (o override entra sozinho) |
| `compose.test.yaml` | **testes**, isolado do dev | `docker compose -f compose.test.yaml up --build -d --wait`, **sempre sozinho** |
| `compose.prod.yaml` | **produção** em Docker (PHP-FPM + nginx) | `docker/deploy-prod.sh deploy` |
| `compose.dev.yaml` | dev alternativo, com Xdebug | `docker compose -f compose.yaml -f compose.dev.yaml up --build -d` (veja as ressalvas abaixo) |
| `compose.simple.yaml` | stack mínimo, sem build próprio | `docker compose -f compose.simple.yaml up -d` (legado; veja abaixo) |

> [!IMPORTANT]
> **Nunca some o `compose.test.yaml` a outro arquivo.** O comando antigo `docker compose -f compose.yaml -f compose.test.yaml ...` agora falha de propósito, porque o volume do banco de dev e o tmpfs do banco de teste cairiam no mesmo diretório. Antes, teste e dev viravam o mesmo projeto Docker: um derrubava o outro.

## Dev (`compose.yaml` + `compose.override.yaml`)

| Serviço | Contêiner | Porta no host | O que é |
|---|---|---|---|
| `app` | `streamvibe_app` | 8000 | a API, servida pelo Symfony CLI (`symfony serve`), `APP_ENV=dev` e `APP_DEBUG=1` |
| `database` | `streamvibe_psql_database` | 5432 | PostgreSQL 16; dados em `./docker/db/data` |
| `mailer` | `mailer` | 8025 (interface) e 1025 (SMTP) | Mailpit: captura todo email que a API manda |

Rede: `streamvibe_network`. O `app` só sobe depois que o banco responde ao `pg_isready`.

### O que é montado e quando é preciso rebuild

O `compose.override.yaml` monta **só** `src/`, `config/`, `templates/` e `translations/`. Todo o resto vem da imagem, copiado no build.

| Você mudou… | No dev | No stack de teste |
|---|---|---|
| `src/`, `config/`, `templates/`, `translations/` | nada a fazer (às vezes um `cache:clear`) | nada a fazer (também são montados) |
| `tests/` | — | nada a fazer (montado) |
| `migrations/` | **rebuild** | `exec app php bin/console doctrine:migrations:migrate -n`, ou `down` e `up` (montado só leitura) |
| `composer.json`, `composer.lock`, `symfony.lock`, `patches/` | **rebuild** (siga a receita [Adicionar ou atualizar uma dependência](Receitas#adicionar-ou-atualizar-uma-dependência)) | **rebuild** |
| `.env`, `.env.dev`, `.env.test` | **rebuild** | **rebuild** |
| `phpunit.dist.xml` | — | **rebuild** |
| `docker/Dockerfile*`, `docker/scripts/entrypoint.sh`, `bin/`, `public/` | **rebuild** | **rebuild** |

Rebuild = `docker compose up --build -d` (no teste, `docker compose -f compose.test.yaml up --build -d --wait`).

> [!IMPORTANT]
> 🔀 **Gitflow:** trocar de branch (`git flow feature checkout outra`, `git checkout develop`) ou trazer o `develop` novo (`git merge develop`) muda arquivos que **não** são montados. Se do outro lado há migration nova ou dependência diferente, faça o rebuild antes de concluir que "quebrou".

## Teste (`compose.test.yaml`)

- **Projeto próprio** (`name: streamvibe_test`): contêineres `streamvibe_test_app` e `streamvibe_test_database`, rede `streamvibe_test_network`. Sobe ao lado do dev sem conflito, e um `down` aqui não encosta no dev.
- **Banco em memória (tmpfs):** cada subida começa vazia, e o entrypoint aplica as migrations. Não há volume para apagar.
- **Postgres no host só em `127.0.0.1:5433`**, para inspecionar. O dev usa a 5432.
- **Sem mailer:** o `phpunit.dist.xml` força `MAILER_DSN=null://null`, e os testes leem os emails pelo coletor do Symfony.
- **Sem porta do app:** o PHPUnit não passa por HTTP.
- **Healthcheck:** o `app` fica *healthy* quando o `GET /health` responde, isto é, depois das migrations e do `cache:clear`. É o que o `--wait` espera. Rodar o PHPUnit antes disso disputa o `var/cache/test` com o entrypoint.

Como rodar os testes: [Testes](Testes).

## As imagens

| Dockerfile | Usado por | Base e conteúdo | Comando |
|---|---|---|---|
| `docker/Dockerfile.minimal` | dev | `php:8.4-cli` + Symfony CLI; extensões `pdo_pgsql`, `intl` e `gd`; dependências de dev (`COMPOSER_NO_DEV=0`); `assets:install`; `secrets:decrypt-to-local` | `symfony serve:start --allow-all-ip --port=8000` |
| `docker/Dockerfile.test` | teste e `compose.dev.yaml` | `php:8.4-cli` + Symfony CLI + **Xdebug** (modo `coverage`); extensões `pdo_pgsql`, `intl`, `gd` e `zip`; dependências de dev | o mesmo |
| `docker/Dockerfile` | produção | `php:8.4-fpm`; `pdo_pgsql`, `intl`, `gd` e `opcache`; `cgi-fcgi` para o healthcheck; **sem** dependências de dev; `APP_ENV=prod` e `APP_DEBUG=0` | `php-fpm` (porta 9000) |

As três instalam exatamente o `composer.lock`. Atualizar dependência é por PR (Dependabot, ou a receita), nunca no build.

### O entrypoint (`docker/scripts/entrypoint.sh`)

As três imagens rodam, a cada subida do contêiner e nesta ordem:

1. `lexik:jwt:generate-keypair --skip-if-exists`: gera o par de chaves JWT só se ele não existir;
2. `doctrine:migrations:migrate --no-interaction`;
3. `cache:clear`;
4. em produção (`php-fpm`), `chown -R www-data:www-data var`, porque os workers do FPM rodam como `www-data`;
5. o comando do contêiner (`exec "$@"`).

Se um passo falha, o contêiner não sobe (`set -e`). Veja `docker compose logs app`.

### O que nunca entra numa imagem

O `.dockerignore` deixa de fora, entre outros:
- as chaves JWT (`config/jwt/*.pem`);
- a chave do cofre de produção;
- os `.env.*.local` e o `.env.local.php`;
- `var/`, `vendor/`, `tests/`… (o Dockerfile de teste recebe `tests/` pela montagem);
- os `compose*.yaml`, os scripts da raiz e todos os `*.md`.

Detalhes em [Configuração e Segredos](Configuração-e-Segredos).

## Produção em Docker (`compose.prod.yaml`)

```mermaid
flowchart LR
    I([Internet]) -- "80 / 443<br/>(NGINX_HTTP_PORT, NGINX_HTTPS_PORT)" --> N["nginx<br/>streamvibe_nginx_prod"]
    N -- "FastCGI app:9000" --> A["app (PHP-FPM)<br/>streamvibe_app_prod"]
    N -. "arquivos estáticos<br/>./public (só leitura)" .-> N
    A --> D[("PostgreSQL<br/>volume streamvibe_database_volume_prod")]
    A --> M["mailer (Mailpit)<br/>volume streamvibe_mailer_data_prod"]
    A --- K[("volume jwt_keys<br/>config/jwt")]
```

- **`app`:** imagem `docker/Dockerfile` (PHP-FPM), **sem porta no host**. Só o nginx fala com ele.
- **Healthcheck do `app`:** chama `GET /health` pelo próprio FPM (`cgi-fcgi`) e espera `"status":"ok"`.
- **nginx** (`docker/nginx/nginx.conf` e `default.conf`):
  - limita requisições: 1 por segundo (rajada de 5) nas rotas de conta (`register`, `login`, `reset-password` e `resend-verification`), e 10 por segundo (rajada de 20) no resto da API;
  - manda cabeçalhos de segurança;
  - bloqueia arquivos sensíveis (`.env`, `composer.*`, `var/`…);
  - repassa o resto ao Symfony.
- **Arquivos estáticos:** o nginx serve o `./public` **do servidor**, montado só leitura, e não o da imagem. Como a imagem de produção não roda `assets:install`, os arquivos do Swagger UI (`public/bundles/`) só existem lá se alguém os gerar. Sem eles a página do Swagger abre sem CSS e JS; o JSON do OpenAPI continua funcionando. Veja [Decisões e Pendências](Decisões-e-Pendências).
- **HTTPS:** o bloco `server` com SSL está comentado no `default.conf`. Para ligar, monte os certificados em `docker/ssl` e descomente.
- **Limites de recursos:** `deploy.resources` em cada serviço (app: 2 GB e 1 CPU).
- **Variáveis e armadilhas** (`MAILER_DSN`, `SENTRY_DSN`, `SYMFONY_DECRYPTION_SECRET`…): [Configuração e Segredos](Configuração-e-Segredos#produção-o-que-configurar).

### `docker/deploy-prod.sh`

> [!IMPORTANT]
> 🔀 **Gitflow:** produção roda **o `master`**, que é o que saiu de um `release` ou `hotfix` com tag. No servidor, antes do `deploy`, faça `git fetch --tags && git checkout <x.y.z>` (a tag da versão) ou `git checkout master && git pull`. Nunca faça deploy de produção a partir de um branch de feature ou do `develop`.

| Comando | O que faz |
|---|---|
| `deploy` | confere as variáveis, faz backup do banco, build, `up`, migrations e health check em `http://localhost:${NGINX_HTTP_PORT}/health` |
| `update` | confere as variáveis, backup, rebuild sem cache, `up`, migrations e `cache:clear` |
| `backup` | `pg_dump` do banco para `./backups/` |
| `restore <arquivo>` | sobrescreve o banco com um backup (pede confirmação) |
| `rollback` | restaura o backup **do banco** mais recente. Não volta o código: para isso, faça checkout da versão anterior e `deploy` |
| `up`, `down`, `restart`, `build`, `rebuild`, `status` | o de sempre, com `-f compose.prod.yaml` |
| `logs`, `logs-app`, `logs-nginx` | logs |
| `health`, `monitoring`, `security`, `ssl`, `cleanup` | verificações e manutenção (`bash docker/deploy-prod.sh help` lista tudo) |
| `scale app=N` | não funciona hoje: o `app` tem `container_name` fixo, e o Docker não cria dois contêineres com o mesmo nome |

## `docker/deploy-dev.sh` (atalhos do dev)

`bash docker/deploy-dev.sh <comando>`. Os mais úteis: `up`, `down`, `restart`, `logs-app`, `shell`, `db-shell`, `status`, `health`, `migrate`, `cache-clear` e `test`. O `test` sobe o stack de teste e roda `./run-tests.sh all`.

> [!WARNING]
> - **`clean` e `reset` rodam `docker system prune -f`**, que apaga contêineres parados, redes sem uso e imagens soltas de **todos** os projetos Docker da máquina, não só deste.
> - Os dois também rodam `down -v`, que **não** zera o banco de dev: os dados ficam em `./docker/db/data`, que é uma pasta, não um volume. Para zerar, veja [Banco de Dados](Banco-de-Dados#tarefas-comuns).
> - **`fixtures` não funciona:** o `DoctrineFixturesBundle` não está instalado, e não há fixtures.
> - **`install`** roda `composer install` com o `composer.json` da imagem, não o da sua pasta.

## Os stacks alternativos

### `compose.dev.yaml` (Xdebug)

Soma-se ao `compose.yaml` e troca o `app` por um com Xdebug (imagem de teste, `XDEBUG_MODE=coverage,debug`, contêiner `streamvibe_app_dev`). Ressalvas de hoje:

- **`TMDB_TOKEN` padrão é falso** (`test_token`). Como é uma variável real, vence o cofre, e o catálogo inteiro responde 502. Suba com o token de verdade: `TMDB_TOKEN='...' docker compose -f compose.yaml -f compose.dev.yaml up --build -d`.
- **`config/` é montado só leitura.** O entrypoint não consegue gerar as chaves JWT; elas precisam já existir em `config/jwt/` (rode o dev padrão uma vez antes).
- **O Xdebug não sabe onde está a IDE:** falta `XDEBUG_CONFIG=client_host=host.docker.internal` (e, no Linux, `extra_hosts: ["host.docker.internal:host-gateway"]`). A porta publicada (`9004:9003`) não é necessária: é o Xdebug que liga para a IDE.
- **Sem o override, o banco usa o volume nomeado** `streamvibe_database_volume`, não a pasta `./docker/db/data` do dev padrão. São dados diferentes.

O que ajustar está em [Decisões e Pendências](Decisões-e-Pendências).

### `compose.simple.yaml`

Usa a imagem pronta `thecodingmachine/php:8.4-v4-cli`, monta o projeto inteiro e roda `composer install` e o servidor embutido do PHP na porta 8000. Ele **não** usa o entrypoint, então não gera as chaves JWT nem aplica as migrations, e não define `MAILER_DSN` para o Mailpit. Considere-o legado: o caminho mantido é o dev padrão.

## Frontend

O front tem o próprio Docker, dentro do submódulo `assets/react` (`compose.yaml` e `compose.override.yaml` dele, porta 5173). Veja [Frontend](Frontend).
