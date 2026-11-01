Como a aplicação recebe a configuração: variáveis de ambiente, arquivos `.env*`, cofres de segredos do Symfony e as chaves do JWT. Em dev e em teste **nada precisa ser configurado**. Esta página serve para entender de onde vem cada valor e para preparar a produção.

## De onde vem o valor de uma variável

O Symfony procura nesta ordem e **para no primeiro valor não vazio**:

```mermaid
flowchart LR
    A["1. Variável de ambiente real<br/>(environment: do compose, CI, Platform.sh)"] -->|ausente ou vazia| B["2. Arquivos .env*<br/>.env → .env.local → .env.&lt;env&gt; → .env.&lt;env&gt;.local<br/>(o último vence)"]
    B -->|ausente ou vazia| C["3. Cofre<br/>config/secrets/&lt;env&gt;/"]
```

1. **Variável de ambiente real.** Os arquivos `.env*` nunca a sobrescrevem.
2. **Arquivos `.env*`**, lidos pelo Dotenv nesta ordem, com o último vencendo: `.env`, `.env.local`, `.env.<APP_ENV>`, `.env.<APP_ENV>.local`.
   - No ambiente `test`, o `.env.local` **não** é lido.
   - Os `*.local` ficam fora do git e das imagens Docker.
3. **Cofre** (`config/secrets/<APP_ENV>/`), consultado **só** se o valor estiver ausente ou vazio nos passos 1 e 2.

> [!IMPORTANT]
> Um valor não vazio num `.env*` **esconde** o segredo do cofre. Por exemplo, o `.env` versionado define `SENTRY_DSN=null` (Sentry desligado) e um `MAILER_DSN` local. O cofre de produção também tem os dois, mas eles só valem se algo mais forte trocar o valor do `.env`: uma variável real, ou um `.env.prod.local` (é o que o Platform.sh gera no build). Antes de "trocar um segredo que não muda nada", confira se um `.env*` ou o compose não está definindo a mesma variável.

Para ver o que está valendo:

| Para | Comando (no contêiner: `docker compose exec app php bin/console …`) |
|---|---|
| quais `.env*` foram lidos e o valor de cada variável neles | `debug:dotenv` (uma só: `debug:dotenv MAILER_DSN`) |
| as variáveis que vieram dos `.env*` nesta execução | `dotenv:show` (comando do projeto; filtro: `dotenv:show TMDB`) |
| os nomes dos segredos do cofre do ambiente | `secrets:list` (com `--reveal`, os valores; não cole em lugar nenhum) |

## As variáveis

| Variável | Para quê | dev | test | prod |
|---|---|---|---|---|
| `APP_ENV` | ambiente do Symfony | `dev` (`compose.override.yaml`) | `test` | `prod` |
| `APP_DEBUG` | modo debug (bloco `debug` nos erros, profiler) | `1` | ligado (o padrão fora de prod) | `0` |
| `APP_SECRET` | segredo do framework, que **assina os links de confirmação de email** e entra no hash dos tokens de troca de senha | valor padrão do `compose.yaml` | `.env.test` | variável real ou cofre |
| `DATABASE_URL` | conexão com o PostgreSQL | `compose.yaml` (`database:5432`, banco `app`) | `compose.test.yaml` (banco `app` + sufixo `_test`) | `compose.prod.yaml` (montada das `POSTGRES_*`) ou o Platform.sh (pela relação `database`) |
| `MAILER_DSN` | envio de email | `smtp://mailer:1025` (Mailpit) | `null://null`, forçado no `phpunit.dist.xml` | variável real ou cofre (veja as armadilhas abaixo) |
| `TMDB_TOKEN` | token do TMDB (*API Read Access Token*) | cofre de dev | cofre de teste | cofre de prod ou variável real |
| `JWT_SECRET_KEY` / `JWT_PUBLIC_KEY` | o par de chaves que assina o JWT: caminho do arquivo **ou** o próprio conteúdo PEM | `.env`: `config/jwt/private.pem` e `public.pem` | forçado para `var/jwt-test/*.pem` | `.env` (arquivos no volume `jwt_keys`) |
| `JWT_PASSPHRASE` | senha da chave privada | `.env` (versionada) | `test`, forçada | `.env`, a não ser que o ambiente defina outra (veja a seção JWT) |
| `CORS_ALLOW_ORIGIN` | regex das origens liberadas para o front | `.env`: `localhost`, `127.0.0.1` e `ui-streamvibe.duckdns.org`, em qualquer porta | `*` | `.env` ou variável real |
| `FRONTEND_UI_DOMAIN` | endereço do front, usado no link do email de troca de senha (`templates/reset_password/email.html.twig`) | `.env.dev`: `http://localhost:5173` | `.env.test` | `compose.prod.yaml` (padrão `http://ui-streamvibe.duckdns.org:5173`) ou variável do Platform.sh. **Obrigatória:** sem ela o `cache:clear` falha |
| `SENTRY_DSN` | envio de erros ao Sentry | `null` (desligado) | sem Sentry | variável real ou `.env.prod.local` (o `null` do `.env` vence o cofre) |
| `SYMFONY_DECRYPTION_SECRET` | a chave que abre o cofre, em base64, quando o arquivo da chave não está presente | — | — | **obrigatória** em produção |

Variáveis só do Docker de produção (lidas pelo `compose.prod.yaml`, não pela aplicação): `POSTGRES_PASSWORD` (obrigatória), `POSTGRES_USER`, `POSTGRES_DB`, `POSTGRES_VERSION`, `NGINX_HTTP_PORT` e `NGINX_HTTPS_PORT`. As que o `compose.prod.yaml` declara e a aplicação **não lê** estão em [Decisões e Pendências](Decisões-e-Pendências).

O frontend tem a sua própria: `VITE_BACKEND_API_DOMAIN` (veja [Frontend](Frontend)).

> [!WARNING]
> **Trocar o `APP_SECRET` invalida** todos os links de confirmação de email já enviados e os tokens de troca de senha em aberto. Troque só de propósito.

## Os cofres (Symfony Secrets)

| Cofre | Segredos | Chave que abre | No git? |
|---|---|---|---|
| `config/secrets/dev/` | `APP_SECRET`, `DATABASE_URL`, `TMDB_TOKEN` | `dev.decrypt.private.php` | sim, junto com a chave |
| `config/secrets/test/` | `TMDB_TOKEN` | `test.decrypt.private.php` | sim, junto com a chave |
| `config/secrets/prod/` | `APP_SECRET`, `DATABASE_URL`, `MAILER_DSN`, `SENTRY_DSN`, `TMDB_TOKEN` | `prod.decrypt.private.php` | o cofre **sim**; a chave **nunca** (`.gitignore` e `.dockerignore`) |

- Os cofres de dev e de teste estão no git **com a chave** de propósito: é o que faz o projeto rodar sem configuração. Eles só abrem em dev e em teste.
- O de produção está no git **cifrado**. Qualquer pessoa pode **gravar** um segredo nele (a chave pública, `prod.encrypt.public.php`, está no git); só quem tem a chave privada consegue **ler**.

### Comandos

```bash
# listar os segredos do cofre de dev
docker compose exec app php bin/console secrets:list

# gravar ou trocar um segredo (pede o valor; não fica no histórico do shell)
docker compose exec app php bin/console secrets:set TMDB_TOKEN                # cofre de dev
docker compose exec app php bin/console secrets:set TMDB_TOKEN --env=prod     # cofre de prod

# apagar um segredo
docker compose exec app php bin/console secrets:remove NOME --env=prod
```

`config/` é montado no contêiner de dev, então o arquivo do cofre muda na sua pasta. A mudança vai num commit (o cofre de prod sai cifrado).

> [!IMPORTANT]
> 🔀 **Gitflow:** trocar um segredo é mudar código, porque o arquivo do cofre entra num commit.
> - **Segredo novo, ou trocado para algo que ainda não está em produção:** `feature/` ou `bugfix/`, por pull request para o `develop`.
> - **Segredo de produção quebrado** (o token do TMDB expirou, o SMTP mudou): `git flow hotfix start <x.y.z>`. Ele chega ao `master` sem levar junto o que ainda está só no `develop`.
>
> Nunca troque segredo com commit direto no `develop` ou no `master`.

**O build de dev e de teste roda `secrets:decrypt-to-local`**, que copia os segredos do cofre de dev para um `.env.dev.local` **dentro da imagem**. Como um `.env*` vence o cofre, um segredo trocado no cofre pode seguir com o valor antigo no contêiner até o rebuild (`docker compose up --build -d`). Na dúvida, faça o rebuild. Hoje os três segredos de dev escapam disso: o `compose.yaml` define `APP_SECRET` e `DATABASE_URL`, e repassa `TMDB_TOKEN` vazio, o que faz o Symfony ir direto ao cofre.

### Usar o seu próprio token do TMDB em dev, sem mexer no cofre

O `compose.yaml` repassa `TMDB_TOKEN` do seu shell, e uma variável real vence o cofre:

```bash
TMDB_TOKEN='seu-token' docker compose up -d
```

## As chaves do JWT

O JWT é assinado em RS256 por um par de chaves (`config/jwt/private.pem` e `public.pem`), protegido pela `JWT_PASSPHRASE`.

| Ambiente | De onde vêm as chaves |
|---|---|
| **dev** | o entrypoint gera o par na primeira subida (`lexik:jwt:generate-keypair --skip-if-exists`), na sua pasta `config/jwt/` (montada). Fica fora do git |
| **teste** | o `tests/bootstrap.php` gera um par próprio em `var/jwt-test/`, com a passphrase `test`, e o `phpunit.dist.xml` força as `JWT_*` para ele. As chaves de dev não entram nos testes |
| **prod (Docker)** | o entrypoint gera o par na primeira subida, no volume `jwt_keys`, que o mantém entre deploys |
| **prod (Platform.sh)** | o repositório não gera as chaves lá: o entrypoint não roda no Platform.sh, e os `.pem` não estão no git. Elas precisam vir das variáveis do projeto: o conteúdo PEM em `JWT_SECRET_KEY` e `JWT_PUBLIC_KEY`, com a `JWT_PASSPHRASE` dele (o Lexik aceita o conteúdo no lugar do caminho). Veja [Decisões e Pendências](Decisões-e-Pendências) |

> [!WARNING]
> - **A passphrase precisa casar com a chave.** O par é gerado com a `JWT_PASSPHRASE` que estiver valendo no momento. Se ela mudar depois, o login passa a falhar.
> - **Em produção, defina uma `JWT_PASSPHRASE` própria antes da primeira subida.** Sem isso vale a do `.env` versionado, a mesma de dev.
> - **Trocar o par de chaves** derruba todos os JWT emitidos. Os refresh tokens continuam valendo e emitem JWTs novos.

Conferir a configuração: `docker compose exec app php bin/console lexik:jwt:check-config`.

## Produção: o que configurar

### Docker (`compose.prod.yaml` + `docker/deploy-prod.sh`)

Exporte no shell antes do deploy. O `deploy-prod.sh` confere as variáveis do **shell**, e o Compose as repassa ao contêiner; nenhum dos dois lê o `.env.prod.local`.

| Variável | Obrigatória | Observação |
|---|---|---|
| `POSTGRES_PASSWORD` | sim | senha do banco de prod |
| `APP_SECRET` | sim | um valor aleatório e longo (`openssl rand -hex 32`) |
| `SYMFONY_DECRYPTION_SECRET` | sim, na prática | sem ela, os segredos que só existem no cofre de prod não são lidos |
| `MAILER_DSN` | sim, na prática | o SMTP real. Veja as armadilhas abaixo |
| `FRONTEND_UI_DOMAIN` | se o front não estiver no domínio padrão | |
| `TMDB_TOKEN` | não | sem ela vale o cofre de prod |

`JWT_PASSPHRASE` e `SENTRY_DSN` **não** são repassadas pelo `compose.prod.yaml` hoje: exportá-las não muda nada. Para usá-las, acrescente-as ao `environment:` do `app` (é uma mudança de código: branch e PR) **antes da primeira subida** no caso da passphrase. Veja [Decisões e Pendências](Decisões-e-Pendências).

Para gerar o `SYMFONY_DECRYPTION_SECRET`, na máquina que tem a chave do cofre de prod:

```bash
php -r 'echo base64_encode(require "config/secrets/prod/prod.decrypt.private.php");'
```

Cole o resultado direto no gerenciador de segredos do servidor ou do CI, sem salvar em arquivo. **Nunca** faça commit dele.

### Armadilhas do `compose.prod.yaml`

- **O Compose lê o `.env` da raiz** para interpolar os `${...}` dos arquivos `compose*.yaml`. Esse `.env` é o do Symfony, versionado. Uma variável que você não exportou pode estar vindo de lá.
- **`MAILER_DSN`:** sem exportar, vale o `${MAILER_DSN:-...}` do compose, que resolve para o `MAILER_DSN` do `.env` (`smtp://127.0.0.1:1025`). Dentro do contêiner `app`, esse endereço não leva a lugar nenhum, e todo email dá **503**. E como é uma variável real, ela também esconde o `MAILER_DSN` do cofre de prod. O serviço `mailer` do `compose.prod.yaml` é um Mailpit: ele **captura** os emails, não entrega.
- **`SENTRY_DSN`:** o `compose.prod.yaml` não a repassa, então vale o `null` do `.env` e o Sentry fica desligado. Para ligar, acrescente a variável ao `environment:` do `app`.

### Platform.sh

- O build roda `secrets:decrypt-to-local --force`, que grava os segredos do cofre num `.env.<env>.local`, e depois `composer dump-env prod`. Para isso, a **chave do cofre de prod** precisa estar no projeto como variável `SYMFONY_DECRYPTION_SECRET`, visível no build. Sem ela o comando falha e o deploy para.
- `FRONTEND_UI_DOMAIN` precisa existir como variável, também no build.
- O `DATABASE_URL` vem da relação `database` (`.platform.app.yaml` e `.platform/services.yaml`).
- As chaves JWT: `JWT_SECRET_KEY`, `JWT_PUBLIC_KEY` e `JWT_PASSPHRASE` como variáveis (veja a tabela acima).
- **Quem dispara o deploy é o Git:** push no `develop` ou no `master` (veja [CI/CD e Deploy](CI-CD-e-Deploy)). Variável nova no Platform.sh vem antes do merge que passa a precisar dela.

Mais sobre o deploy em [CI/CD e Deploy](CI-CD-e-Deploy).

## Criar uma variável nova

Siga a receita [Nova variável de ambiente ou segredo](Receitas#nova-variável-de-ambiente-ou-segredo).
