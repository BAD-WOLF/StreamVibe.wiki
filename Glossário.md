Os termos que aparecem no código, nas conversas e nesta wiki, em ordem alfabética.

| Termo | O que é | Veja |
|---|---|---|
| **`action_required`** | campo do erro que diz ao cliente o próximo passo: `email_verification` ou `request_new_token` | [Tratamento de Erros](Tratamento-de-Erros) |
| **Adaptador** | a classe da Infrastructure que implementa uma porta (`TmdbApiService`, `EmailVerifier`…) | [Arquitetura](Arquitetura#portas-e-adaptadores) |
| **API Platform** | biblioteca que, aqui, só declara as rotas e gera o OpenAPI. Quem atende é o nosso controller | [Arquitetura](Arquitetura#por-que-api-platform-se-os-controllers-são-nossos) |
| **Auto-mapping** | o mecanismo que transforma o Response DTO no JSON `{success, data, message}` | [Auto-Mapping](Auto-Mapping) |
| **`#[AutoMapFromDto]`** | o atributo que liga um Output ao seu Response DTO | [Auto-Mapping](Auto-Mapping) |
| **Branch fixo** | `master` (produção) e `develop` (integração). Nunca recebem commit direto | [Git e Contribuição](Git-e-Contribuição) |
| **Bugfix** | branch `bugfix/<nome>` do Gitflow: correção de algo que ainda não está em produção. Sai do `develop` e volta por PR | [Git e Contribuição](Git-e-Contribuição) |
| **Caso de uso (UseCase)** | a classe da Application que faz uma coisa, com um método `execute()`. Dá nome a todas as peças da funcionalidade | [Arquitetura](Arquitetura) |
| **CI** | o workflow `symfony.yml` do GitHub Actions, que roda as três suítes de teste | [CI/CD e Deploy](CI-CD-e-Deploy) |
| **Cofre (vault)** | os segredos cifrados do Symfony, em `config/secrets/<ambiente>/` | [Configuração e Segredos](Configuração-e-Segredos#os-cofres-symfony-secrets) |
| **`Compound`** | constraint do Symfony que junta outras; é como se faz uma regra de validação reaproveitável (`NewPassword`, `LanguageCode`, `ImageEndpoint`) | [Validação](Validação) |
| **Contrato** | o JSON que cada rota devolve, igual ao que o Swagger documenta | [Filosofia do Projeto](Filosofia-do-Projeto) |
| **DAMA** | o DAMA DoctrineTestBundle: cada teste roda numa transação desfeita no fim | [Testes](Testes) |
| **`develop`** | o branch de integração: o próximo release. Cada push nele publica no ambiente develop do Platform.sh | [Git e Contribuição](Git-e-Contribuição) |
| **Deploy** | publicar uma versão. Aqui ele é automático, a cada push no `develop` ou no `master` | [CI/CD e Deploy](CI-CD-e-Deploy) |
| **Detached HEAD** | estado de um submódulo depois do `git submodule update`: aponta para um commit, não para um branch | [Git e Contribuição](Git-e-Contribuição#submódulos-front-e-wiki) |
| **Domain** | a camada de dentro: entidades, interfaces de repositório e exceções. Não conhece framework | [Arquitetura](Arquitetura) |
| **DTO** | objeto que só carrega dados: o **Request DTO** (a entrada, com as regras de validação) e o **Response DTO** (a saída, que vira o `data`) | [Convenções de Código](Convenções-de-Código#dtos-application) |
| **EntryPoint** | classe vazia com `#[ApiResource]` que declara a rota e a documentação de um endpoint. **Não confunda** com o entrypoint do Docker | [Como Criar um Endpoint](Como-Criar-um-Endpoint) |
| **Entrypoint (Docker)** | o script `docker/scripts/entrypoint.sh`, que roda a cada subida do contêiner: chaves JWT, migrations, `cache:clear` | [Docker e Ambientes](Docker-e-Ambientes#o-entrypoint-dockerscriptsentrypointsh) |
| **Envelope** | a forma fixa das respostas: `{success, data, message}` no sucesso e `{success, error}` no erro | [Auto-Mapping](Auto-Mapping) |
| **Espelhamento** | a regra de que cada funcionalidade tem as mesmas peças, nos mesmos lugares e com os mesmos nomes | [Filosofia do Projeto](Filosofia-do-Projeto) |
| **`ExceptionListener`** | quem transforma qualquer exceção numa resposta de erro JSON com o status certo | [Tratamento de Erros](Tratamento-de-Erros) |
| **Feature** | branch `feature/<nome>` do Gitflow: funcionalidade, refatoração, documentação ou dependência. Sai do `develop` e volta por PR | [Git e Contribuição](Git-e-Contribuição) |
| **Finish** | o comando do git-flow que fecha um branch (`git flow release finish …`). No backend e no front, feature e bugfix fecham pelo merge do PR, não pelo finish | [Git e Contribuição](Git-e-Contribuição) |
| **FPM (PHP-FPM)** | o processo PHP da imagem de produção, que o nginx chama por FastCGI na porta 9000 | [Docker e Ambientes](Docker-e-Ambientes) |
| **Gateway** | outro nome da porta do TMDB (`MovieDatabaseGatewayInterface`) | [Filmes e Pessoas](Filmes-e-Pessoas) |
| **git-cz** | o padrão das mensagens de commit: `tipo: emoji descrição` (`feat: 🎸 …`) | [Git e Contribuição](Git-e-Contribuição#commits) |
| **Gitflow** | o modelo de branches do projeto (`master`, `develop`, `feature/`, `bugfix/`, `release/`, `hotfix/`, `support/`), usado pelo git-flow ou por um plugin da IDE | [Git e Contribuição](Git-e-Contribuição) |
| **Healthcheck** | a verificação que diz se um contêiner está pronto. A API expõe `GET /health` (`{"status":"ok"}`) | [Docker e Ambientes](Docker-e-Ambientes) |
| **Hotfix** | branch `hotfix/<x.y.z>` do Gitflow: correção urgente de produção. Sai do `master` e volta para `master` e `develop`, com tag | [Git e Contribuição](Git-e-Contribuição) |
| **Infrastructure** | a camada de fora: HTTP, banco, TMDB, email, Docker. Implementa as portas | [Arquitetura](Arquitetura) |
| **`JsonBody`** | o leitor do corpo JSON com tipos garantidos; todo controller com corpo o usa | [Validação](Validação) |
| **JWT** | o token de acesso, assinado em RS256, válido por 1 hora | [Autenticação e Segurança](Autenticação-e-Segurança) |
| **`language`** | o parâmetro de query com o idioma do **conteúdo** do TMDB (`pt-BR`). Não confunda com o `_locale` | [Filmes e Pessoas](Filmes-e-Pessoas) |
| **Lexik** | o LexikJWTAuthenticationBundle: login e JWT | [Autenticação e Segurança](Autenticação-e-Segurança) |
| **`_locale`** | o prefixo da rota (`en`, `pt_BR`, `es`): o idioma das **mensagens** da API | [Visão Geral](Visão-Geral#idiomas) |
| **Mailpit** | o servidor de email de mentira do dev: captura tudo e mostra em <http://localhost:8025> | [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento) |
| **`master`** | o branch de produção. Só recebe código por `release` e `hotfix`, e cada push nele publica em produção | [Git e Contribuição](Git-e-Contribuição) |
| **Migration** | a classe em `migrations/` que muda o esquema do banco. Roda sozinha a cada subida e a cada deploy | [Banco de Dados](Banco-de-Dados#migrations) |
| **Model (pasta)** | `Model/` dentro de uma funcionalidade da `ApiPlatform`, onde fica o Output; no `DTO/Response`, onde ficam os itens de lista | [Auto-Mapping](Auto-Mapping) |
| **`NOTA (mês/ano)`** | o comentário que registra, no próprio arquivo, o que mudou e por quê | [Convenções de Código](Convenções-de-Código#comentários-nota) |
| **`operationId`** | o nome da operação no OpenAPI (`GetPersonExternalIds`) | [Convenções de Código](Convenções-de-Código#nomes) |
| **Output** | a classe que é o corpo de sucesso de uma rota (`success`, `data`, `message`) e o schema do Swagger | [Auto-Mapping](Auto-Mapping) |
| **Platform.sh** | a hospedagem onde o `develop` e o `master` são publicados | [CI/CD e Deploy](CI-CD-e-Deploy#platformsh) |
| **Porta (port)** | a interface da Application que diz **o que** ela precisa de fora (`MovieDatabaseGatewayInterface`, `EmailVerificationInterface`…) | [Arquitetura](Arquitetura#portas-e-adaptadores) |
| **PR** | pull request: o único caminho de uma feature ou de um bugfix até o `develop` | [Git e Contribuição](Git-e-Contribuição) |
| **Refresh token** | o token de 30 dias que troca um JWT vencido por outro, sem login | [Autenticação e Segurança](Autenticação-e-Segurança#renovação) |
| **Release** | branch `release/<x.y.z>` do Gitflow: prepara uma versão. Sai do `develop` e vai para `master` e `develop`, com tag | [Git e Contribuição](Git-e-Contribuição) |
| **`RequestValidator`** | quem valida um Request DTO no começo do caso de uso | [Validação](Validação) |
| **`RouteRequirement`** | as regex dos parâmetros de rota (`INTEGER` = `\d{1,18}`, `PATH_SEGMENT`) | [Convenções de Código](Convenções-de-Código#php) |
| **Sentry** | o serviço que recebe os erros de produção | [Configuração e Segredos](Configuração-e-Segredos) |
| **Stack de teste** | o `compose.test.yaml`: os contêineres isolados onde os testes rodam, com banco em memória | [Testes](Testes) |
| **Submódulo** | um repositório dentro de outro: o front (`assets/react`) e a wiki (`StreamVibe.wiki`) dentro do backend | [Git e Contribuição](Git-e-Contribuição#submódulos-front-e-wiki) |
| **Suíte** | um grupo de testes do PHPUnit: `Unit`, `Integration` e `Application`. Rodam uma de cada vez | [Testes](Testes) |
| **Support** | branch `support/<nome>` do Gitflow, para manter versões antigas. Sem uso hoje | [Git e Contribuição](Git-e-Contribuição) |
| **Tag** | o marcador de versão (`1.0.0`) que o `finish` de release e de hotfix cria. Sobe com `git push --tags` | [Git e Contribuição](Git-e-Contribuição) |
| **tmpfs** | disco em memória. O banco de teste roda nele e começa vazio a cada subida | [Docker e Ambientes](Docker-e-Ambientes) |
| **TMDB** | The Movie Database: de onde vêm filmes, pessoas e imagens | [Filmes e Pessoas](Filmes-e-Pessoas) |
| **`type`** | o identificador estável de um erro (`user_validation_error`, `business_logic_error`…) | [Tratamento de Erros](Tratamento-de-Erros#as-exceções-de-domínio) |
