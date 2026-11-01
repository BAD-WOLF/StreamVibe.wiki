A imagem do topo da [Home](Home) é o **mapa da infraestrutura**: tudo o que faz o StreamVibe rodar, do computador de quem desenvolve até a produção, numa figura só.

[![Mapa da infraestrutura do StreamVibe](https://raw.githubusercontent.com/wiki/BAD-WOLF/StreamVibe/images/mapa-infraestrutura.png)](https://raw.githubusercontent.com/wiki/BAD-WOLF/StreamVibe/images/mapa-infraestrutura.png)

## Para que serve

- **Dar a visão de conjunto em um minuto:** onde cada coisa roda, com que configuração, e como o código chega à produção.
- **Servir de índice:** cada ramo tem uma página que o detalha.
- **Mostrar valores reais:** as folhas são os valores que estão nos arquivos (nomes de contêiner, portas, imagens, comandos), não exemplos.

## Como ler

Do centro para fora: cada nível detalha o anterior.

| Ramo | Cor | O que mostra | Detalhes em |
|---|---|---|---|
| **Ambientes** | rosa, à esquerda | dev, test e prod: como sobem, `APP_ENV`, email, banco, segredos e monitoramento | [Docker e Ambientes](Docker-e-Ambientes) e [Configuração e Segredos](Configuração-e-Segredos) |
| **Gitflow** | rosa, à esquerda | os branches, de onde cada um sai e para onde volta, o formato dos commits e a regra de ouro | [Git e Contribuição](Git-e-Contribuição) |
| **Platform.sh** | amarelo, à esquerda | o `.platform.app.yaml` e a pasta `.platform/`: serviços, aplicação, rotas, hooks, crons e as variáveis que o projeto precisa ter | [CI/CD e Deploy](CI-CD-e-Deploy) |
| **Serviços do Docker Compose** | roxo, à direita | os três stacks (dev, teste e produção) e o entrypoint comum às imagens | [Docker e Ambientes](Docker-e-Ambientes) |
| **CI/CD (GitHub Actions)** | laranja, à direita | o workflow de testes, o de deploy e o Dependabot | [CI/CD e Deploy](CI-CD-e-Deploy) |

Repare que o ramo do Gitflow fica colado ao de Ambientes e ao do Platform.sh, e não é à toa: **o branch decide o ambiente.** Push no `develop` publica no ambiente develop, e push no `master`, em produção.

## O que mudou em relação ao mapa anterior

O mapa anterior foi desenhado no Miro antes da revisão de out/2026. Mudou:

- **CI/CD:** saíram a matriz de Node (20.x e 22.x), o `npm install` e o `npm run dev`, porque o front virou repositório próprio. Entraram as três suítes do PHPUnit em passos separados, o cofre de teste, os gatilhos reais do workflow, o ambiente e os segredos do deploy e o Dependabot.
- **Docker Compose:** além do stack de dev, aparecem o stack de teste isolado (banco em memória) e o de produção (nginx + PHP-FPM, volume das chaves JWT, limites de recursos), e o entrypoint. O dev usa o `docker/Dockerfile.minimal`; o `docker/Dockerfile` é o de produção.
- **Ambientes:** dev e test viraram ramos separados, porque o teste não tem mailer (`null://null`) e tem banco em memória e chaves JWT próprias.
- **Gitflow:** além dos tipos de branch, mostra de onde cada um sai, para onde volta e como volta (pull request ou `finish`), os branches fixos e o padrão de commit.
- **Platform.sh:** entraram as rotas, o `build flavor`, o disco da aplicação e as variáveis que o projeto precisa ter.

## Versão em texto

O mesmo conteúdo da imagem, para buscar com Ctrl+F, copiar um valor ou ler com leitor de tela.

<details>
<summary>Abrir o mapa em texto</summary>

#### Ambientes

- Dev
  - Como sobe
    - docker compose up --build -d
    - compose.yaml + compose.override.yaml
  - Variável APP_ENV
    - dev (APP_DEBUG=1)
  - API
    - http://localhost:8000 (Symfony CLI)
    - Swagger em /pt_BR/api/docs
  - Serviço de E-mail
    - Contêiner Mailpit (axllent/mailpit)
    - SMTP 1025 · interface 8025
    - Sem autenticação
  - Banco
    - PostgreSQL 16 · banco app · porta 5432
    - Dados em ./docker/db/data
  - Segredos
    - Cofre config/secrets/dev (com a chave, no git)
- Test
  - Como sobe
    - compose.test.yaml, sempre sozinho
    - ./run-tests.sh all (uma suíte de cada vez)
  - Variável APP_ENV
    - test
  - Serviço de E-mail
    - Nenhum: MAILER_DSN=null://null
    - E-mails lidos pelo coletor do Symfony
  - Banco
    - app_test em memória (tmpfs)
    - 127.0.0.1:5433
  - Chaves JWT
    - Par próprio em var/jwt-test
- Prod
  - Onde roda
    - Platform.sh (ambientes develop e master)
    - ou Docker: nginx + PHP-FPM
  - Variável APP_ENV
    - prod (APP_DEBUG=0)
  - Serviço de E-mail
    - SMTP Hostinger externo
  - Runtime Stability & Intelligence Monitoring
    - Sentry.io
  - Segredos
    - Cofre config/secrets/prod
    - Chave: SYMFONY_DECRYPTION_SECRET

#### Gitflow

- Ferramenta
  - git flow (CLI) ou plugin da IDE
  - git flow init -d
- Branches fixos
  - master: produção (deploy automático)
  - develop: integração (deploy automático)
- Branches de trabalho
  - Feature
    - feature/&lt;nome&gt; · sai do develop
    - volta por PR para o develop
  - Bugfix
    - bugfix/&lt;nome&gt; · sai do develop
    - volta por PR para o develop
  - Release
    - release/&lt;x.y.z&gt; · sai do develop
    - finish: master + tag + develop
  - Hotfix
    - hotfix/&lt;x.y.z&gt; · sai do master
    - finish: master + tag + develop
  - Support
    - support/&lt;nome&gt; · versões antigas (sem uso hoje)
- Commits
  - tipo: emoji descrição (padrão git-cz)
  - feat · fix · refactor · chore · docs
  - style · test · perf · ci
- Regra de ouro
  - Nada de commit ou push direto em develop ou master

#### Platform.sh

- Serviços
  - postgresql:16
    - Disk: 1024 MB
    - Database: "app"
    - Endpoint: "app" com privilégio admin
- Aplicação
  - Type
    - php:8.4
  - Runtime Ext
    - apcu
    - mbstring
    - sodium
    - ctype
    - iconv
    - pdo_pgsql
  - Build flavor
    - none
  - Disk
    - 1024 MB
  - Web Root
    - public (expires 1h)
  - Passthru
    - /index.php
  - Relationship
    - database → database:app
  - Mount
    - /var/cache → local: var/cache
- Rotas
  - https://{all}/ → app:http
  - http://{all}/ → redireciona para https
- Hooks
  - Build
    - symfony cloud configurator
    - NODE_VERSION=22 symfony-build
    - secrets:decrypt-to-local --force
    - composer dump-env prod
  - Deploy
    - symfony-deploy
- Crons
  - Security-Check
    - 50 23 \* \* \* (composer audit em produção)
  - Clean-Expired-Sessions
    - 17,47 \* \* \* \* (php-session-clean)
- Variáveis necessárias
  - SYMFONY_DECRYPTION_SECRET (visível no build)
  - FRONTEND_UI_DOMAIN
  - JWT_SECRET_KEY · JWT_PUBLIC_KEY · JWT_PASSPHRASE

#### Serviços do Docker Compose

- Dev
  - Arquivos
    - compose.yaml + compose.override.yaml
  - Rede
    - streamvibe_network
  - Banco-Postgres
    - Container Name
      - streamvibe_psql_database
    - Imagem
      - postgres:16-alpine
    - Env
      - POSTGRES_DB
      - POSTGRES_USER
      - POSTGRES_PASSWORD
    - Healthcheck
      - pg_isready
      - Timeout: 5s
      - Retries: 5
      - Start Period: 60s
    - Porta
      - 5432:5432
    - Volume
      - ./docker/db/data (bind mount, rw)
  - Aplicação
    - Container Name
      - streamvibe_app
    - Build
      - "." + docker/Dockerfile.minimal
    - Porta
      - 8000:8000
    - Ambiente
      - APP_ENV=dev · APP_DEBUG=1
      - MAILER_DSN=smtp://mailer:1025
    - Montagens
      - src · config · templates · translations
    - Depende de
      - Postgres (service_healthy) · mailer
  - Mailer
    - Container Name
      - mailer
    - Imagem
      - axllent/mailpit
    - Portas
      - 1025 (SMTP) · 8025 (interface)
- Teste
  - Arquivo
    - compose.test.yaml (sempre sozinho)
  - Projeto e rede
    - streamvibe_test · streamvibe_test_network
  - Banco-Postgres
    - streamvibe_test_database
    - Banco app_test em tmpfs (memória)
    - 127.0.0.1:5433
    - Healthcheck pg_isready (2s, 30 tentativas)
  - Aplicação
    - streamvibe_test_app
    - docker/Dockerfile.test (Xdebug coverage)
    - Healthcheck: curl /health
    - Montagens
      - tests · src · config
      - templates · translations
      - migrations (só leitura)
- Produção
  - Arquivo
    - compose.prod.yaml
  - Rede
    - streamvibe_network_prod
  - Nginx
    - streamvibe_nginx_prod · nginx:alpine
    - Portas 80 e 443
    - Limite: contas 1 req/s · API 10 req/s
  - Aplicação
    - streamvibe_app_prod · PHP-FPM na 9000
    - docker/Dockerfile (sem dependências de dev)
    - Volume jwt_keys → config/jwt
    - Healthcheck: cgi-fcgi /health
    - Limite: 2 GB · 1 CPU
  - Banco-Postgres
    - streamvibe_psql_database_prod
    - Banco streamvibe_prod
    - Volume streamvibe_database_volume_prod
    - Limite: 1 GB · 0,5 CPU
  - Mailer
    - streamvibe_mailer_prod · Mailpit
    - Volume streamvibe_mailer_data_prod
- Entrypoint (todas as imagens)
  - 1\. Gera as chaves JWT, se faltarem
  - 2\. Aplica as migrations
  - 3\. cache:clear
  - 4\. Inicia o servidor

#### CI/CD (GitHub Actions)

- Testes Symfony (symfony.yml)
  - Gatilhos
    - Push em branch sem "/" (develop, master)
    - Pull request para branch sem "/" (develop, master)
  - Serviços Efêmeros
    - postgres:16-alpine (app_test)
    - Mailpit
  - Passos
    - Checkout
    - Setup-PHP@v2 (PHP 8.4 · intl, gd, pdo_pgsql, sodium, zip)
    - Copy .env.test.local
    - Cache Composer (vendor)
    - composer install
    - Cofre de teste + migrations (env=test)
    - PHPUnit: Unit
    - PHPUnit: Integration
    - PHPUnit: Application
- Deploy em Platform.sh (deploy.yaml)
  - Gatilhos
    - Push em develop ou master
  - Ambiente do GitHub
    - StreamVibe
    - Segredos
      - PLATFORM_API_TOKEN
      - PLATFORMSH_PROJECT_ID
      - PLATFORMSH_SSH_HOST
  - Passos
    - Checkout (histórico completo)
    - Instala CLI Platform.sh
    - Configura Projeto Remoto
    - Carrega Certificado SSH
    - ssh-keyscan
    - platform push -e ${{ github.ref_name }} -f
  - Atenção
    - Não espera os testes passarem
- Dependabot (dependabot.yml)
  - composer · github-actions · docker
  - Semanal, com PRs para o develop

</details>

## Como atualizar

Atualize o mapa sempre que mudar a infraestrutura: um `compose*.yaml`, um Dockerfile, o `.platform*`, um workflow, o Dependabot, os ambientes ou o fluxo de branches. A imagem é gerada de um texto, então não há o que redesenhar.

> [!IMPORTANT]
> 🔀 **Gitflow:** a wiki é um repositório com Gitflow próprio. Abra uma feature nela antes de mexer (`git flow feature start mapa-infraestrutura`), e publique pelo fluxo da wiki (veja [Git e Contribuição](Git-e-Contribuição#a-wiki-também-segue-o-fluxo)). Uma mudança de infraestrutura no código e a mudança no mapa saem no mesmo release.

1. **Edite o texto.** Ele fica no `MAPA`, no começo de `ferramentas/gerar_mapa.py`:
   - um item por linha, com dois espaços de indentação por nível;
   - os ramos principais começam com `[lado cor]`, por exemplo `[direita roxo] Serviços do Docker Compose`.
2. **Gere as imagens** na pasta da wiki:
   ```bash
   pip install pillow fonttools playwright   # uma vez
   playwright install chromium               # uma vez
   python3 ferramentas/gerar_mapa.py
   ```
   O script gera `images/mapa-infraestrutura.svg` (com a fonte embutida) e `images/mapa-infraestrutura.png` (em densidade 2x, nítido ao ampliar). A fonte é a Inter SemiBold; se ela estiver em outro lugar, passe `--fonte /caminho/Inter-SemiBold.otf`.
3. **Atualize a versão em texto** desta página com a saída de `python3 ferramentas/gerar_mapa.py --markdown`.
4. **Faça commit** do script, das duas imagens e desta página juntos.

A Home mostra a imagem pelo endereço `https://raw.githubusercontent.com/wiki/BAD-WOLF/StreamVibe/images/mapa-infraestrutura.png`, que sempre aponta para o `master` da wiki. Não é preciso mudar o link a cada atualização.
