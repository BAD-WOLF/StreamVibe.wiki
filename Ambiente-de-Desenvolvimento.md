Do zero até a API respondendo na sua máquina, com uma conta criada e um token na mão. Tudo roda em Docker: você **não** precisa de PHP, Composer nem Symfony CLI instalados (são opcionais; veja o fim da página).

## 1. Pré-requisitos

| Ferramenta | Observação |
|---|---|
| **Git** | qualquer versão recente |
| **git-flow (AVH)** | o projeto segue o Gitflow. No WSL ou Ubuntu: `sudo apt install git-flow`. Um plugin de Git Flow da sua IDE também serve (veja [Git e Contribuição](Git-e-Contribuição#a-ferramenta)) |
| **Docker** com **Compose v2** (`docker compose`, com espaço) | no Windows, use o Docker Desktop com integração WSL2 |
| **Chave SSH no GitHub** | o submódulo do frontend usa URL SSH (`git@github.com:...`). Sem chave, veja a alternativa no passo 2 |

> [!TIP]
> **Windows + WSL2:** clone o projeto **dentro** do sistema de arquivos do WSL (por exemplo `~/projetos/StreamVibe`), não em `/mnt/c/...`. Fica muito mais rápido, e as permissões e os fins de linha se comportam como no Linux. Configure o editor para salvar com fim de linha **LF**: scripts `.sh` com CRLF não rodam.

## 2. Clonar (com os submódulos)

```bash
git clone --recurse-submodules https://github.com/BAD-WOLF/StreamVibe.git
cd StreamVibe
git checkout develop
git submodule update --init --recursive
```

- `develop` é o branch de trabalho; `master` é o de produção (veja [Git e Contribuição](Git-e-Contribuição)).
- Os submódulos são o frontend (`assets/react`) e esta wiki (`StreamVibe.wiki`).

**Sem chave SSH no GitHub:** antes de clonar, faça o Git trocar SSH por HTTPS. Os dois repositórios são públicos.

```bash
git config --global url."https://github.com/".insteadOf "git@github.com:"
```

## 3. Configurar o Gitflow

Uma vez por clone, antes de qualquer commit:

```bash
git checkout master && git checkout develop   # cria os dois localmente a partir do remoto
git flow init -d                              # aceita os padrões do projeto
git config --get-regexp gitflow               # deve mostrar master, develop e os prefixos feature/, bugfix/…
```

> [!IMPORTANT]
> 🔀 **Gitflow:** a partir daqui, todo trabalho começa com `git flow feature start <nome>` (ou `bugfix`), a partir do `develop` atualizado. **Nunca** faça commit direto no `develop` nem no `master`: um push neles dispara o deploy no Platform.sh. O passo a passo está em [Git e Contribuição](Git-e-Contribuição).

## 4. Segredos e chaves: o que já vem pronto

Para desenvolver você **não precisa configurar nada**:

- **Cofre de dev** (`config/secrets/dev/`): está no git junto com a chave que o abre. O token do TMDB e os outros segredos de dev já funcionam.
- **Chaves JWT** (`config/jwt/*.pem`): ficam fora do git. Na primeira subida, o contêiner as gera sozinho (`lexik:jwt:generate-keypair --skip-if-exists`) com a `JWT_PASSPHRASE` do `.env`, e elas ficam na sua pasta `config/jwt/`.

Os detalhes (ordem dos `.env`, cofres, produção) estão em [Configuração e Segredos](Configuração-e-Segredos).

## 5. Subir

```bash
docker compose up --build -d
```

A primeira vez demora alguns minutos, porque constrói a imagem e instala as dependências do `composer.lock`. Esse comando usa automaticamente `compose.yaml` + `compose.override.yaml` e sobe três serviços:

| Serviço | Endereço | O que é |
|---|---|---|
| `app` | <http://localhost:8000> | a API (servidor do Symfony CLI, `APP_ENV=dev`) |
| `database` | `localhost:5432` (usuário `app`, banco `app`) | PostgreSQL 16; os dados ficam em `./docker/db/data` e sobrevivem ao `down` |
| `mailer` | <http://localhost:8025> (interface) · SMTP na 1025 | Mailpit: captura todos os emails enviados em dev |

Ao subir, o `app` roda o entrypoint (`docker/scripts/entrypoint.sh`) nesta ordem:
1. gera as chaves JWT, se faltarem;
2. aplica as migrations;
3. limpa e aquece o cache;
4. só então inicia o servidor.

Acompanhe com:

```bash
docker compose logs -f app
```

`src/`, `config/`, `templates/` e `translations/` são montados no contêiner: o que você edita vale na hora, sem rebuild.

## 6. Conferir

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

Abra o Swagger em <http://localhost:8000/pt_BR/api/docs>.

## 7. Primeira conta, login e chamada protegida

**Cadastro.** A senha precisa ter pelo menos 12 caracteres, ser forte e não constar em vazamentos conhecidos. A última checagem consulta a internet.

```bash
curl -s -X POST http://localhost:8000/pt_BR/api/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"dev@example.com","password":"Vt9#qLm2$Rz8!pWx","agreeTerms":true}'
# 201 {"success":true,"data":{"user_id":1},"message":"..."}
```

**Confirmação.** Abra o Mailpit (<http://localhost:8025>), abra o email "Please confirm your email address" e clique no link. Ele abre `GET /pt_BR/api/verify/email?...`, que responde `"verified": true`. Sem confirmar, o login é recusado.

**Login.** Ele fica fora do prefixo de idioma:

```bash
curl -s -X POST http://localhost:8000/api/login_check \
  -H 'Content-Type: application/json' \
  -d '{"email":"dev@example.com","password":"Vt9#qLm2$Rz8!pWx"}'
# {"token":"eyJ...","refresh_token":"..."}
```

**Chamada protegida.** Copie o `token` e use:

```bash
TOKEN='cole-o-token-aqui'
curl -s http://localhost:8000/pt_BR/api/movies/popular -H "Authorization: Bearer $TOKEN"
```

No Swagger: **Authorize** → `Bearer <token>`.

## 8. Rodar os testes

Os testes têm um stack próprio, que sobe ao lado do dev sem conflito:

```bash
./run-tests.sh all     # sobe o stack de teste se precisar e roda Unit, Integration e Application, uma por vez
```

Veja [Testes](Testes). Rode **uma suíte de cada vez**, como o script faz.

## 9. Parar, recomeçar e zerar

| Para | Comando |
|---|---|
| parar o dev (os dados ficam) | `docker compose down` |
| subir de novo | `docker compose up -d` (com `--build` se mudou Dockerfile, `composer.*` ou `.env*`) |
| zerar o banco de dev | `docker compose exec app php bin/console doctrine:database:drop --force` → `... doctrine:database:create` → `... doctrine:migrations:migrate -n` |
| parar o stack de teste | `docker compose -f compose.test.yaml down` |

## 10. Frontend (opcional)

O front tem Docker próprio, dentro do submódulo:

```bash
cd assets/react
docker compose up --build -V     # http://localhost:5173 (Vite em modo dev, com o código montado)
```

Ele chama a API em `VITE_BACKEND_API_DOMAIN`, que no `.env.development` é `http://localhost:8000`. Veja [Frontend](Frontend) e a [wiki do front](https://github.com/BAD-WOLF/react-front-streamvibe/wiki).

> [!IMPORTANT]
> 🔀 **Gitflow:** o front é **outro repositório**, com o próprio `develop` e o próprio `master`. Dentro de `assets/react` você está em "detached HEAD". Para mexer nele: `cd assets/react && git checkout develop && git flow init -d`, e siga o fluxo do front. Mudanças no front não entram pelo backend.

## 11. IDE

- **PhpStorm / VS Code com Dev Containers:** o `.devcontainer/devcontainer.json` usa `compose.yaml` + `compose.override.yaml`, o serviço `app` e a pasta `/app`. Abrir o projeto "no contêiner" dá ao editor o PHP 8.4 com todas as extensões.
- **Xdebug:** o stack padrão de dev não tem Xdebug. Há um stack alternativo com Xdebug (`compose.dev.yaml`), descrito em [Docker e Ambientes](Docker-e-Ambientes).

## Sem Docker (opcional)

Dá para rodar a API direto na máquina, usando os contêineres só para banco e mailer. Precisa de:
- PHP 8.4 com as extensões `intl`, `gd`, `pdo_pgsql`, `sodium` e `zip`;
- Composer;
- o [Symfony CLI](Downloading-and-Installing-Symfony-CLI).

Depois:

```bash
docker compose up -d database mailer
composer install
php bin/console lexik:jwt:generate-keypair --skip-if-exists
php bin/console doctrine:migrations:migrate -n
symfony serve
```

Neste modo, crie um `.env.dev.local` (fica fora do git) com `DATABASE_URL` apontando para `127.0.0.1:5432`, banco `app`, e `MAILER_DSN=smtp://127.0.0.1:1025`. Valores definidos em arquivos `.env` têm prioridade sobre o cofre (veja [Configuração e Segredos](Configuração-e-Segredos)). O caminho recomendado continua sendo o Docker.

O `composer install` na sua máquina também instala **hooks de git** (pacote `brainmaestro/composer-git-hooks`): depois de cada `checkout` e de cada `merge`, eles rodam `git submodule update --init --recursive`, que devolve o front e a wiki ao commit gravado no backend. Veja [Git e Contribuição](Git-e-Contribuição#submódulos-front-e-wiki).
