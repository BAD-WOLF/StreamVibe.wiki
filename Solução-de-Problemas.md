Os problemas mais comuns, com a causa e a correção. Procure pelo sintoma (Ctrl+F com a mensagem de erro funciona bem). Resolveu algo que não estava aqui? Acrescente, pelo Gitflow da wiki.

**Primeiro passo de quase tudo:**

```bash
docker compose ps                 # os contêineres estão de pé?
docker compose logs --tail=100 app
```

Em dev, a resposta de erro da API traz um bloco `debug` com o arquivo, a linha e a mensagem original (veja [Tratamento de Erros](Tratamento-de-Erros)).

## Subir o ambiente

| Sintoma | Causa | Correção |
|---|---|---|
| `bind: address already in use` ao subir | outro programa já usa a porta 8000, 5432, 8025 ou 1025 (um PostgreSQL local, outro projeto) | pare o outro programa, ou mude a porta do lado do host no `compose.override.yaml` |
| o contêiner `app` sobe e cai, ou fica reiniciando | um passo do entrypoint falhou: chaves JWT, migrations ou `cache:clear` | `docker compose logs app` mostra qual. Os casos comuns estão nas linhas abaixo |
| `Environment variable not found: "FRONTEND_UI_DOMAIN"` (ou outra) | a variável não existe naquele ambiente | veja [Configuração e Segredos](Configuração-e-Segredos#as-variáveis). Em produção ela é obrigatória |
| as migrations falham na subida (`could not translate host name`, `Connection refused`) | o banco não estava pronto, ou o `DATABASE_URL` aponta para o lugar errado | `docker compose up -d` de novo. O `app` espera o banco ficar *healthy*; se persistir, confira o `DATABASE_URL` |
| `/bin/bash^M: bad interpreter` ao rodar um `.sh` | o script foi salvo com fim de linha CRLF (Windows) | `sed -i 's/\r$//' run-tests.sh`, e configure o editor para LF. O `.gitattributes` já força LF no checkout |
| `Permission denied` ao rodar `./run-tests.sh` | o arquivo perdeu a permissão de execução | `bash run-tests.sh all`, ou `chmod +x run-tests.sh` |
| arquivos que você não consegue apagar em `docker/db/data`, `var/` ou `vendor/` | foram criados pelo contêiner, como root | `sudo chown -R "$USER": docker/db/data var vendor` (no WSL também) |
| `docker compose -f compose.yaml -f compose.test.yaml …` falha (volume e tmpfs no mesmo caminho) | é o comando antigo. O stack de teste agora roda sozinho | `docker compose -f compose.test.yaml up --build -d --wait` |
| `Permission denied (publickey)` no `git clone --recurse-submodules` | o submódulo do front usa URL SSH, e você não tem chave no GitHub | `git config --global url."https://github.com/".insteadOf "git@github.com:"` e clone de novo (veja [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento)) |
| mudei o `.env`, o `composer.json`, uma migration… e nada mudou | esses arquivos não são montados; vêm da imagem | rebuild: `docker compose up --build -d` (a lista completa está em [Docker e Ambientes](Docker-e-Ambientes#o-que-é-montado-e-quando-é-preciso-rebuild)) |
| classe não encontrada depois de um `composer require` | os arquivos do Composer não voltaram para a sua pasta, ou faltou o rebuild | siga a receita [Adicionar ou atualizar uma dependência](Receitas#adicionar-ou-atualizar-uma-dependência) |
| `bash docker/deploy-dev.sh fixtures` falha | o `DoctrineFixturesBundle` não está instalado, e não há fixtures | não use; crie dados pela API ou com SQL |

## Login e JWT

| Sintoma | Causa | Correção |
|---|---|---|
| `401 {"code":401,"message":"JWT Token not found"}` | faltou o cabeçalho, ou o formato está errado | `Authorization: Bearer <token>`, com o espaço e sem aspas |
| `401 "Invalid JWT Token"` | token cortado, ou emitido em outro ambiente (outro par de chaves) | faça login de novo no mesmo ambiente |
| `401 "Expired JWT Token"` | o JWT vale 1 hora | renove com o `refresh_token` (`POST /{locale}/api/token/refresh`), ou faça login |
| login responde 401 "Almost there! Check your email to activate your account!!" | a conta não confirmou o email | abra o email no Mailpit (<http://localhost:8025>) e clique no link; ou confirme por SQL (veja [Banco de Dados](Banco-de-Dados#tarefas-comuns)) |
| login responde 401 "Invalid credentials." | email ou senha errados | confira os dois; a senha diferencia maiúsculas |
| login dá 500, "Unable to create a signed JWT from the given configuration." | faltam as chaves JWT, ou a `JWT_PASSPHRASE` não abre a chave privada | `docker compose exec app php bin/console lexik:jwt:check-config`. Em **dev**: apague `config/jwt/*.pem` e reinicie o `app`, que gera um par novo (os tokens antigos deixam de valer) |
| o refresh responde 401 | refresh token vencido (30 dias) ou revogado; a troca de senha revoga todos | faça login de novo |

## Rotas e respostas

| Sintoma | Causa | Correção |
|---|---|---|
| 404 em `/pt-BR/api/...`, `/fr/api/...` ou `/PT/api/...` | o prefixo aceita só `en`, `pt_BR` e `es` | `/pt_BR/api/...` (com sublinhado). É uma regra de segurança; veja [Autenticação e Segurança](Autenticação-e-Segurança#o-idioma-do-caminho-é-restrito-e-isso-é-uma-regra-de-segurança) |
| 404 em `/api/movies/popular` | faltou o prefixo de idioma; só o login fica sem ele | `/pt_BR/api/movies/popular` |
| 404 com um id enorme (`/movies/123456789012345678901`) | a rota aceita ids de até 18 dígitos | é o esperado; ids de 1 a 999999999 são válidos |
| rota nova dá 404 | a EntryPoint não está em `src/Infrastructure/ApiPlatform/`, ou o cache está velho | `cache:clear` e `debug:router <nome_da_rota>` |
| 500 com "Cannot map DTO of type … No mapper registered" | o Output não tem `#[AutoMapFromDto]`, está fora de uma pasta `Model/`, ou o cache está velho | veja [Auto-Mapping](Auto-Mapping#como-depurar) |
| 400 "Invalid request body" | o corpo não é um objeto JSON válido (ou é uma lista) | confira o JSON e o `Content-Type: application/json` |
| 503 `email_delivery_error` no cadastro ou na troca de senha | o email não saiu. Em dev, o `mailer` está de pé? Em prod Docker, o `MAILER_DSN` padrão não leva a lugar nenhum | dev: `docker compose up -d mailer`. Prod: [as armadilhas do compose.prod.yaml](Configuração-e-Segredos#armadilhas-do-composeprodyaml) |
| 502 `external_service_error` nas rotas de filmes e pessoas | o TMDB recusou o token | confira o `TMDB_TOKEN` (em dev vem do cofre). O `debug` mostra a mensagem original |
| 503 `external_service_error` nas rotas de filmes e pessoas | sem internet até o TMDB, ou o TMDB limitou as chamadas (`Retry-After`) | confira a rede do contêiner (`docker compose exec app curl -sI https://api.themoviedb.org`) |
| cadastro ou troca de senha dá **500** sem internet | a regra de senha consulta o haveibeenpwned (`NotCompromisedPassword`); sem rede, a consulta lança exceção | tenha internet. A checagem só fica desligada nos testes (veja [Decisões e Pendências](Decisões-e-Pendências)) |
| o navegador bloqueia com erro de CORS | a origem do front não casa com o `CORS_ALLOW_ORIGIN` | acrescente o domínio à regex no `.env` (veja [Frontend](Frontend)) |
| o Swagger mostra um campo que o JSON não tem, ou o contrário | o Response DTO e a documentação se separaram | rode o `OpenApiContractTest` e confira os `#[Ignore]` e `#[SerializedName]` |
| `<img src="…/api/image/…">` não aparece (401) | as rotas de imagem exigem JWT, e o navegador não manda o token numa tag `<img>` | use as URLs prontas do TMDB (`poster_url`…) ou busque com o token (veja [Imagens](Imagens)) |

## Testes

| Sintoma | Causa | Correção |
|---|---|---|
| "OK, but there were issues!" com dezenas de avisos | o PHPUnit rodou sem `--testsuite`, e as suítes `All` e `Safe` repetem arquivos | rode uma suíte de cada vez: `./run-tests.sh all` (veja [Testes](Testes)) |
| aparece `[error] Uncaught PHP Exception … NotFoundHttpException … No route found` no meio da saída | um teste pediu um caminho **fora** da API que dá 404; o Symfony registra todo 404 assim, e o logger padrão escreve no terminal | não é falha. Num teste novo, peça com `HTTP_ACCEPT: application/json`, como o `ApiAccessControlTest` faz no `/test/mapping` |
| testes de filmes, pessoas e imagens falham com 503 | o contêiner (ou o runner) está sem internet; esses testes vão ao TMDB | confira a rede. Os outros testes não dependem dela |
| erros de cache logo depois de subir o stack de teste | o PHPUnit rodou antes de o entrypoint terminar | suba com `--wait` (o `run-tests.sh` já faz isso) |
| teste novo não acha uma tabela ou coluna nova | o stack de teste já estava de pé e não recebeu a migration nova | `docker compose -f compose.test.yaml exec app php bin/console doctrine:migrations:migrate -n`, ou `down` e `up` |
| mudei o `phpunit.dist.xml` e nada mudou | ele vem da imagem de teste | `docker compose -f compose.test.yaml up --build -d --wait` |
| o `SimpleRepositoryTest` aparece como pulado | ele procura o banco no host `database`, que só existe na rede do Docker | no stack de teste ele roda; no CI, é pulado (veja [Testes](Testes#testes-no-ci)) |

## Logs

| Pergunta | Resposta |
|---|---|
| onde estão os logs? | `docker compose logs -f app` |
| por que não vejo meus `info` e `warning`? | o projeto não tem Monolog. O logger padrão do Symfony escreve no terminal só a partir de `error`. Em **dev**, o profiler guarda tudo: abra o link do cabeçalho `X-Debug-Token-Link` da resposta, ou <http://localhost:8000/_profiler> |
| e em produção? | os `error` e `critical` vão para o stderr do contêiner e para o Sentry, se o `SENTRY_DSN` estiver ligado (veja [Configuração e Segredos](Configuração-e-Segredos)) |

## Git e Gitflow

| Sintoma | Causa | Correção |
|---|---|---|
| `Fatal: Not a gitflow-enabled repo yet` | o clone não foi configurado | `git flow init -d` (veja [Git e Contribuição](Git-e-Contribuição#configurar-uma-vez-por-clone)) |
| `git flow` diz que `develop` ou `master` não existe | os branches só existem no remoto | `git checkout master && git checkout develop`, e `git flow init -d` |
| fiz commit no `develop` sem querer | trabalho fora do fluxo | se **não** deu push, siga o "Deu errado?" de [Git e Contribuição](Git-e-Contribuição#deu-errado). Se deu push, não reescreva nada: avise a equipe (o ambiente develop já recebeu o deploy) e desfaça com `git revert`, num `bugfix/` por PR |
| terminei o release, e o deploy não aconteceu | faltou o push | `git push origin master develop --tags` |
| o CI não rodou no meu branch | push em branch com `/` não dispara o workflow | abra o pull request para o `develop`: é ele que dispara o CI |
| `git status` mostra `assets/react` ou `StreamVibe.wiki` como modificados | o submódulo está num commit diferente do gravado no backend | `git submodule update --init --recursive`. Se a intenção é **atualizar** o ponteiro, faça num branch `feature/` (veja [Receitas](Receitas#atualizar-o-submódulo-do-front-ou-da-wiki)) |

> [!IMPORTANT]
> 🔀 **Gitflow:** a correção de um problema também é uma mudança. Se ela mexe em arquivo do repositório, nasce num branch: `bugfix/` se o problema ainda não chegou à produção, `hotfix/` se chegou. "Só um ajuste rápido no `develop`" é exatamente o tipo de atalho que desorganiza o trabalho de todo mundo.
