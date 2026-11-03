Duas listas: o que **parece estranho mas é de propósito** (para ninguém "consertar" uma decisão), e o que **ainda está em aberto** (para ninguém achar que está resolvido). Situação em nov/2026.

> [!IMPORTANT]
> 🔀 **Gitflow:** resolver uma pendência é uma mudança como qualquer outra:
> - `feature/` ou `bugfix/`, por pull request;
> - `hotfix/`, se afeta produção agora.
>
> Ao resolver, tire o item desta página no mesmo movimento, pelo Gitflow da wiki. E mudar uma decisão da primeira lista pede conversa com a equipe **antes** do branch.

## Decisões

| Decisão | Por quê | Onde ler mais |
|---|---|---|
| **Gitflow à risca, com pull request para o `develop`** | organização é um ponto forte do projeto, e o deploy é automático por branch: um atalho publica sem revisão | [Git e Contribuição](Git-e-Contribuição) |
| **API Platform só para rotas e OpenAPI; os controllers são nossos** | rotas e documentação tipadas num lugar só, com o comportamento inteiramente nosso (sem *providers* nem *processors*) | [Arquitetura](Arquitetura#por-que-api-platform-se-os-controllers-são-nossos) |
| **Mapeamento do Doctrine em XML, fora do Domain** | o Domain não conhece framework nenhum | [Banco de Dados](Banco-de-Dados#mapeamento-xml-fora-do-domain) |
| **Cofres de dev e de teste no git, com a chave** | o projeto roda sem configurar nada. Eles só abrem em dev e em teste; o de produção fica fora | [Configuração e Segredos](Configuração-e-Segredos#os-cofres-symfony-secrets) |
| **Mapeamento DTO → JSON estrito, sem fallback** | um formato improvisado esconderia o erro; falhar alto mostra onde está | [Auto-Mapping](Auto-Mapping) |
| **Falha de email responde 503**, e não um 200 que finge que deu certo | o cliente precisa saber que o email não saiu (no cadastro, a conta fica criada e dá para pedir o reenvio) | [Cadastro e Verificação de Email](Cadastro-e-Verificação-de-Email) |
| **O prefixo de idioma aceita só `en`, `pt_BR` e `es`** | com qualquer valor, rotas protegidas escapavam do firewall | [Autenticação e Segurança](Autenticação-e-Segurança#o-idioma-do-caminho-é-restrito-e-isso-é-uma-regra-de-segurança) |
| **`trailers`, `teasers` e `clips` repetem itens de `videos`** | são o objetivo do endpoint de vídeos (decisão de ago/2026, registrada no `GetMovieVideosResponse`). É a única exceção à regra de não repetir informação no JSON | [Filmes e Pessoas](Filmes-e-Pessoas#os-campos-calculados) |
| **Alguns nomes antigos de rota e `operationId` ficaram** (`registerUser`, `ResetPasswordSolicitation`, `api_verify_email`…) | não quebrar clientes que já os usam. Nome novo segue a convenção | [Convenções de Código](Convenções-de-Código#nomes) |
| **Os testes rodam uma suíte de cada vez**; as suítes `All` e `Safe` continuam no `phpunit.dist.xml` | juntas, as suítes repetem arquivos e geram avisos. `All` e `Safe` não atrapalham quando a suíte é escolhida, e podem servir para usos pontuais | [Testes](Testes) |
| **A imagem de produção não tem dependências de dev**; as de dev e de teste têm | produção leva só o necessário | [Docker e Ambientes](Docker-e-Ambientes#as-imagens) |
| **O link de troca de senha abre o front; o de confirmação de email abre a API** | o de troca de senha precisa de um formulário; o de confirmação só confirma. Mudar o segundo está nas pendências | [Troca de Senha](Troca-de-Senha) |

## Pendências

### Segurança

| Pendência | Situação | Próximo passo |
|---|---|---|
| **Enumeração de contas** | dá para descobrir se um email tem conta: o cadastro e o reenvio respondem 409 para conta verificada, e a troca de senha, 403 para conta não verificada. E o `GET /verify/email/status/{userId}` é público e diz se um id existe e se verificou | decidir quanto disso é aceitável para a experiência do front; o padrão seguro é resposta genérica e igual para todos os casos |
| **Limite de tentativas no login e no cadastro** | só existe no nginx do Docker de produção; no Platform.sh, nenhum | `login_throttling` no `security.yaml` (precisa do `symfony/rate-limiter`) |
| **`JWT_PASSPHRASE` de produção** | no Docker, o `compose.prod.yaml` não repassa a variável, então vale a do `.env` versionado (a mesma de dev). No Platform.sh, idem se a variável não for criada | repassar `JWT_PASSPHRASE` no `environment:` do `app`, e definir uma própria antes da primeira subida de cada produção |
| **Proteção dos branches no GitHub** | nada impede um push direto no `develop` ou no `master`, e o deploy não espera os testes | proteger os dois (exigir PR e CI verde) e fazer o deploy depender do workflow de testes |
| **CI no push de feature** | o filtro `"*"` não casa com `feature/…`, então o CI só roda no PR | trocar para `"**"`, se a equipe quiser o CI também no push |

### Infraestrutura

| Pendência | Situação | Próximo passo |
|---|---|---|
| **Chaves JWT no Platform.sh** | o repositório não as fornece (o entrypoint não roda lá, e os `.pem` não estão no git) | variáveis `JWT_SECRET_KEY`, `JWT_PUBLIC_KEY` e `JWT_PASSPHRASE` no projeto, ou gerar no hook de deploy num mount |
| **`compose.prod.yaml`: email** | o `MAILER_DSN` padrão leva a `127.0.0.1` dentro do contêiner, e o serviço `mailer` é um Mailpit (captura, não entrega) | exigir `MAILER_DSN` real no `check_env` e decidir se o Mailpit sai da produção |
| **`compose.prod.yaml`: Sentry** | o `SENTRY_DSN` não é repassado, então vale o `null` do `.env` | repassar a variável no `environment:` do `app` |
| **`compose.prod.yaml`: variáveis que ninguém lê** | `TRUSTED_PROXIES`, `TRUSTED_HOSTS`, `LOG_LEVEL` e `CACHE_DSN` não são lidas pela aplicação. O Symfony lê `SYMFONY_TRUSTED_PROXIES` e `SYMFONY_TRUSTED_HOSTS` | renomear as duas primeiras e remover as outras, ou passar a usá-las |
| **`compose.prod.yaml`: arquivos estáticos** | o nginx serve o `./public` do servidor, e a imagem não roda `assets:install`; o Swagger UI fica sem CSS e JS | gerar `public/bundles` no build e servir da imagem |
| **`compose.prod.yaml`: `scale`** | o `container_name` fixo impede mais de uma instância | tirar o `container_name` do `app`, se for preciso escalar |
| **`compose.dev.yaml` (Xdebug)** | `TMDB_TOKEN` falso por padrão, `config/` só leitura, Xdebug sem `client_host`, banco em volume diferente do dev padrão e `DATABASE_TEST_URL` sem uso | atualizar, espelhando o `compose.override.yaml` (veja [Docker e Ambientes](Docker-e-Ambientes#composedevyaml-xdebug)) |
| **`compose.simple.yaml`** | não roda o entrypoint (sem chaves JWT nem migrations) e não configura o mailer | decidir: atualizar ou remover |
| **`docker/deploy-prod.sh`** | a mensagem do `check_env` manda definir as variáveis no `.env.prod.local`, mas nem o script nem o Compose leem esse arquivo | corrigir a mensagem (exportar no shell, ou usar `--env-file`) |
| **`docker/deploy-dev.sh`** | `fixtures` chama um bundle que não está instalado; `clean` e `reset` rodam `docker system prune -f`, que afeta todos os projetos da máquina | corrigir ou remover o `fixtures`; trocar o `prune` global por limpeza só do projeto |
| **Logs** | sem Monolog, o logger padrão descarta `info` e `warning` fora do profiler de dev | instalar o `symfony/monolog-bundle` e mandar os logs para o stderr, com nível por ambiente |
| **Limpeza periódica** | refresh tokens vencidos e pedidos de troca de senha vencidos se acumulam | cron no Platform.sh com `gesdinet:jwt:clear` e com a limpeza dos pedidos (`removeExpiredRequests()` já existe no repositório) |
| **Sufixo do banco de teste duplicado** | o `doctrine.yaml` define `_test%env(default::TEST_TOKEN)%`, e o `config/packages/test/doctrine.yaml`, `_test`, que vence. O `TEST_TOKEN` (ParaTest) não tem efeito | deixar uma definição só |
| **`SimpleRepositoryTest` pulado no CI** | procura o host `database`, que não existe no runner | `DATABASE_HOST=127.0.0.1` no passo do CI |

### Código

| Pendência | Situação | Próximo passo |
|---|---|---|
| **`src/Infrastructure/Form/`** | FormTypes da época das telas Twig. Ninguém os usa, e nem carregam: o `symfony/form` não está instalado | remover |
| **`ResetPasswordValidationException`** | sem uso | remover, ou usar |
| **`verify_property_hooks_migration.php`** (raiz) | aponta para classes que mudaram de lugar; falharia se rodado | remover, ou atualizar |
| **Docblock das EntryPoints no Swagger** | o API Platform usa o docblock da classe (em português, com as `NOTA`s) como descrição dos schemas da rota | mover o histórico para fora do docblock da classe, ou definir a descrição explicitamente |
| **Catálogos de tradução** | não existem: as mensagens saem em inglês em todos os idiomas | criar `translations/messages.pt_BR.yaml` e `messages.es.yaml` (veja [Receitas](Receitas#traduzir-as-mensagens-da-api)) |
| **Senha vazada sem internet** | o `NotCompromisedPassword` lança exceção quando não alcança o haveibeenpwned, e o cadastro dá 500 | decidir entre `skipOnError: true` (aceita a senha sem checar) e manter o erro, mas como 503 |
| **Link de confirmação de email** | abre a API, que responde JSON. A página do front que faz isso já existe (`/{locale}/auth/verify-email`) | apontar o link do email para `{FRONTEND_UI_DOMAIN}/{locale}/auth/verify-email?expires&id&signature&token` |
| **Métodos do TMDB sem endpoint** | `getUpcoming()`, `getMovieGenres()` e `discoverMovies()` estão no adaptador, fora da porta | entram na porta quando ganharem endpoint (o `upcoming` é o exercício do [Comece Aqui](Comece-Aqui)) |
| **Séries** | não há endpoints de séries; da TV, só os créditos de uma pessoa | quando o produto pedir |
| **`docs/` e `tests/*.md`** | documentação antiga, de antes da wiki. Parte está desatualizada | a wiki é a referência; consolidar ou apontar para ela |

### Dependências

| Pendência | Situação | Próximo passo |
|---|---|---|
| **Symfony 7.4 e 8 misturados** | parte dos componentes está em 8.x (`framework-bundle` 8.0.15) e parte em 7.4 (`security-bundle` 7.4.15) | alinhar tudo no 8, junto com o item abaixo |
| **GesdinetJWTRefreshTokenBundle 1.5.1 → 3.x** | o 3.0 exige Symfony 8.0, PHP 8.4, Lexik 3 e DBAL 4, acrescenta colunas novas (`family`…) e torna o `check_path` obrigatório | branch próprio, com migration e testes do refresh |
| **`phpunit/phpunit` no `require`** | está nas dependências da aplicação, e não nas de dev, então vai para a imagem de produção | mover para o `require-dev` |

### Frontend

O front acompanhou a API em nov/2026 e usa todas as rotas (veja [Frontend](Frontend)). O que ainda falta para ele é do lado do backend:

| Pendência | Situação | Próximo passo |
|---|---|---|
| **Id de quem está logado** | o JWT não traz o id da conta, e o `reset-password/requests/{userId}` pede esse id. O front usa o `user_id` que o cadastro devolveu naquele navegador | pôr o `id` no payload do JWT (um listener de `JWTCreatedEvent`) ou criar um `GET /me` |
| **`Retry-After` no CORS** | o `expose_headers` só tem `Link`: depois de um 429, o front não sabe quanto esperar | acrescentar `Retry-After` ao `expose_headers` do `nelmio_cors.yaml` |

As outras pendências que o front sente já estão nas tabelas acima: o link de confirmação de email, os catálogos de tradução e as rotas que ainda não existem (gêneros, discover e séries).
