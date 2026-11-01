Como o código sai do seu branch e chega à produção. Resumo: **o deploy é o Git.** Push no `develop` publica no ambiente develop, e push no `master`, em produção. Não existe botão de deploy, nem outro caminho.

## O caminho do código

```mermaid
flowchart LR
    F["feature/* ou bugfix/*<br/>(seu branch)"] -- "pull request para o develop" --> CI{{"CI: testes<br/>(symfony.yml)"}}
    CI -- "verde + revisão → merge" --> D["develop"]
    D -- "push" --> DD["deploy.yaml"] --> PD[("Platform.sh<br/>ambiente develop")]
    D -- "git flow release start/finish" --> M["master + tag x.y.z"]
    H["hotfix/*<br/>(sai do master)"] -- "git flow hotfix finish" --> M
    M -- "push origin master develop --tags" --> DM["deploy.yaml"] --> PM[("Platform.sh<br/>produção")]
```

> [!IMPORTANT]
> 🔀 **Gitflow:** é por causa deste desenho que o fluxo é inegociável. Um commit direto no `develop` vai para o ambiente develop **sem CI e sem revisão**; um commit direto no `master` vai para **produção**. O único jeito certo de cada coisa chegar lá: feature e bugfix por pull request, release e hotfix pelo `finish` com tag. Veja [Git e Contribuição](Git-e-Contribuição).

## Os workflows do GitHub Actions

Ficam em `.github/workflows/`. Acompanhe cada execução na aba **Actions** do repositório.

### Testes: `symfony.yml` ("Symfony")

**Quando roda:**
- em **push** para branches cujo nome não tem `/` (na prática, `develop` e `master`);
- em **pull request** para esses branches.

O filtro é `branches: ["*"]`, e no GitHub Actions o `*` não casa com `/`. Por isso o push num `feature/…` **não** dispara o CI, e o PR para o `develop` dispara.

**O que faz**, num `ubuntu-latest`:

| Passo | Detalhe |
|---|---|
| serviços | `postgres:16-alpine` (banco `app_test`, com healthcheck) e Mailpit |
| PHP | `shivammathur/setup-php@v2`, PHP 8.4 com `intl`, `gd`, `pdo_pgsql`, `sodium` e `zip`, sem driver de cobertura |
| `.env.test.local` | cópia do `.env.test`, se não existir |
| cache do Composer | a pasta `vendor`, pela hash do `composer.lock` |
| dependências | `composer install` (sem scripts) |
| banco | `secrets:decrypt-to-local --env=test --force` (o token do TMDB do cofre de teste) e `doctrine:migrations:migrate --env=test` |
| testes | `vendor/bin/phpunit --testsuite=Unit --no-coverage`, depois `Integration` e depois `Application`, **um passo para cada** |

- **Permissões:** só leitura do conteúdo (`permissions: contents: read`).
- **Internet:** os testes de filmes, pessoas e imagens chamam o TMDB de verdade (o runner tem internet).
- **Pulados no CI:** os 9 testes do `SimpleRepositoryTest` (veja [Testes](Testes#testes-no-ci)).

### Deploy: `deploy.yaml` ("Deploy to Platform.sh")

**Quando roda:** em todo **push** no `develop` ou no `master`.

**O que faz:**
1. checkout com o histórico completo (`fetch-depth: 0`);
2. instala a CLI do Platform.sh;
3. aponta para o projeto (`project:set-remote`);
4. gera o certificado SSH (`ssh-cert:load`) e registra o host (`ssh-keyscan`);
5. `platform push -p <projeto> -e <branch> -f`: envia o branch para o ambiente de mesmo nome no Platform.sh.

**Segredos**, no ambiente `StreamVibe` do GitHub (Settings → Environments):

| Segredo | O que é |
|---|---|
| `PLATFORM_API_TOKEN` | token de API do Platform.sh (vira `PLATFORMSH_CLI_TOKEN`) |
| `PLATFORMSH_PROJECT_ID` | id do projeto no Platform.sh |
| `PLATFORMSH_SSH_HOST` | host SSH do Platform.sh, para o `known_hosts` |

> [!WARNING]
> **O deploy não espera os testes.** São workflows independentes, disparados pelo mesmo push. Um `develop` com teste quebrado é publicado assim mesmo. O que protege é o fluxo: código só entra no `develop` por pull request com CI verde (veja [Decisões e Pendências](Decisões-e-Pendências)).

### Dependabot (`.github/dependabot.yml`)

Toda semana, o Dependabot abre pull requests **para o `develop`** com atualizações de:
- pacotes do Composer (até 5 PRs abertos de uma vez);
- actions do GitHub;
- imagens Docker da pasta `docker/`.

Os PRs passam pelo CI como qualquer outro. Revise e faça o merge como se fosse uma feature. O nome do branch é `dependabot/…`, criado pelo próprio GitHub: é a única exceção de nome tolerada.

## Platform.sh

A configuração está no repositório:

| Arquivo | O que define |
|---|---|
| `.platform.app.yaml` | a aplicação: PHP 8.4 e extensões (`apcu`, `mbstring`, `sodium`, `ctype`, `iconv`, `pdo_pgsql`), disco de 1024 MB, raiz web `public` com *passthru* para `/index.php`, a relação com o banco, o mount de `/var/cache`, os hooks e os crons |
| `.platform/services.yaml` | o serviço `database`: `postgresql:16`, 1024 MB, banco `app`, endpoint `app` com privilégio de admin |
| `.platform/routes.yaml` | `https://{all}/` vai para a aplicação; `http://{all}/` redireciona para https |

**Hooks:**

| Hook | Comandos | O que fazem |
|---|---|---|
| `build` | configurador do Symfony Cloud, `NODE_VERSION=22 symfony-build`, `symfony console secrets:decrypt-to-local --force`, `composer dump-env prod` | instala as dependências, otimiza o autoloader e prepara o cache; grava os segredos do cofre num `.env.<env>.local`; compila os `.env*` num `.env.local.php` |
| `deploy` | `symfony-deploy` | troca o cache pelo do build e aplica as migrations (o DoctrineMigrationsBundle está instalado) |

**Crons:**
- `security-check`, às 23:50 (UTC) todo dia: `composer audit`, só no ambiente de produção;
- `clean-expired-sessions`, aos minutos 17 e 47 de cada hora: `php-session-clean`.

**Variáveis que o projeto precisa ter** no Platform.sh: `SYMFONY_DECRYPTION_SECRET` (visível no build), `FRONTEND_UI_DOMAIN`, e as chaves JWT (`JWT_SECRET_KEY`, `JWT_PUBLIC_KEY` e `JWT_PASSPHRASE`). O porquê de cada uma está em [Configuração e Segredos](Configuração-e-Segredos#platformsh).

## Antes de publicar uma versão

Antes do `git flow release finish` (ou do `hotfix finish`):

- [ ] o CI do último merge no `develop` está verde;
- [ ] o ambiente develop do Platform.sh está de pé e o `GET /health` responde `{"status":"ok"}`;
- [ ] migrations novas foram revisadas (o `symfony-deploy` vai aplicá-las em produção);
- [ ] variável nova já existe no Platform.sh **antes** do push que precisa dela;
- [ ] o [Histórico de Mudanças](Histórico-de-Mudanças) e a wiki estão atualizados;
- [ ] mudança de contrato da API combinada com o [Frontend](Frontend).

Depois do push (`git push origin master develop --tags`), acompanhe o "Deploy to Platform.sh" na aba Actions e confira o `/health` de produção.

## Desfazer um deploy ruim

- **Nunca** com `push --force` no `master`.
- **O código:** desfaça com um **hotfix**: `git flow hotfix start <x.y.z>`, `git revert` dos commits do problema, `git flow hotfix finish` e push com `--tags`. O deploy da correção é o mesmo caminho de sempre.
- **Os dados:** se uma migration estragou dados, o código não resolve sozinho. Use os backups do Platform.sh, e combine com a equipe antes.

## Produção em Docker (alternativa)

Para um servidor próprio, sem Platform.sh, há o `compose.prod.yaml` e o `docker/deploy-prod.sh`. Não há workflow para ele: o deploy é manual, no servidor, sempre a partir do `master` ou de uma tag de versão. Veja [Docker e Ambientes](Docker-e-Ambientes#produção-em-docker-composeprodyaml).
