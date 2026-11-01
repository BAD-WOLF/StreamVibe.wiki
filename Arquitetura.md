O backend segue **Clean Architecture** em três camadas, todas dentro de `src/`. As dependências apontam só para dentro: a Infrastructure conhece a Application, a Application conhece o Domain, e o Domain não conhece ninguém.

```mermaid
flowchart TB
    subgraph INF["Infrastructure — o mundo de fora"]
        direction LR
        EP["ApiPlatform<br/>EntryPoint (rota + Swagger)<br/>Output (corpo de sucesso)"]
        CT["Http<br/>Controller · ExceptionListener · JsonBody"]
        AD["Adaptadores<br/>TmdbApiService · EmailVerifier · PasswordResetManager<br/>RefreshTokenRevoker · GdImageProcessor · Repositories"]
    end
    subgraph APP["Application — o que o sistema faz"]
        direction LR
        UC["UseCase (execute)"]
        DTO["DTO: Request · Response · Model"]
        PT["Portas (interfaces)"]
    end
    subgraph DOM["Domain — as regras e os conceitos"]
        direction LR
        EN["Entidades<br/>User · RefreshToken · ResetPasswordSolicitation"]
        RI["Interfaces de repositório"]
        EX["Exceções de domínio"]
    end
    INF --> APP --> DOM
    AD -. implementa .-> PT
    AD -. implementa .-> RI
```

## As três camadas

### Domain (`src/Domain`)

O coração. Não depende de framework nenhum.

| Pasta | Conteúdo |
|---|---|
| `User/Entity/User.php` | a conta: email, senha (hash), papéis e se o email foi verificado |
| `User/Repository/UserRepositoryInterface.php` | o que se pode pedir sobre usuários (buscar por email ou id, salvar…) |
| `Authentication/Entity/` | `RefreshToken` e `ResetPasswordSolicitation` (o pedido de troca de senha) |
| `Authentication/Repository/` | a interface do repositório de pedidos de troca de senha |
| `Exception/` | `DomainException` e as exceções específicas (validação, não encontrado, conflito, serviço externo…), cada uma com seu `type` e status HTTP. Veja [Tratamento de Erros](Tratamento-de-Erros) |

As entidades **não têm atributos do Doctrine**: o mapeamento é XML, em `src/Infrastructure/Persistence/Doctrine/Mapping`. Veja [Banco de Dados](Banco-de-Dados).

### Application (`src/Application`)

O que o sistema faz, módulo por módulo: `Authentication`, `Movie`, `Person` e `Image`. Cada módulo tem a mesma forma:

```
src/Application/<Módulo>/
├── DTO/<Funcionalidade>/
│   ├── Request/<Caso>Request.php        ← entrada + regras de validação
│   └── Response/<Caso>Response.php      ← saída (vira o "data" do JSON)
│       └── Model/<Item>.php             ← itens de listas (um filme, um vídeo…)
├── UseCase/<Funcionalidade>/<Caso>UseCase.php   ← um método público: execute()
├── Port/                                 ← interfaces que a Infrastructure implementa
└── Shared/                               ← o que só esse módulo reaproveita
```

O que todos os módulos reaproveitam fica em `src/Application/Shared`:

| Arquivo | Para quê |
|---|---|
| `RequestValidator.php` | valida um Request DTO e lança `UserValidationException` com as mensagens. Veja [Validação](Validação) |
| `Gateway/MovieDatabaseGatewayInterface.php` | a **porta** para o banco de filmes (o TMDB) |
| `TmdbImageUrlBuilder.php` | monta as URLs prontas das imagens (`poster_url`, `url_w500`…) |
| `DateYearExtractor.php` / `RatingPercentageCalculator.php` | os campos calculados `release_year` e `rating_percentage` |
| `Validation/LanguageCode.php` | a regra do `?language=` (`pt`, `pt-BR`…) |

### Infrastructure (`src/Infrastructure`)

Tudo o que fala com o mundo de fora: HTTP, banco, TMDB, email, disco.

| Pasta | Conteúdo |
|---|---|
| `ApiPlatform/<Módulo>/<Funcionalidade>/` | `<Caso>EntryPoint.php` (classe vazia que só declara rota e Swagger) e `Model/<Caso>Output.php` (o corpo de sucesso) |
| `ApiPlatform/Shared/` | o auto-mapping (`Attribute`, `Mapper`, `Trait`), esquemas do Swagger (`OpenApi`) e requisitos de rota (`Routing/RouteRequirement.php`) |
| `Http/Controller/<Módulo>/<Funcionalidade>/` | `<Caso>Controller.php`: lê a requisição, chama o UseCase e devolve o JSON |
| `Http/Controller/Health/` | `GET /health` (fora do prefixo da API) |
| `Http/Controller/Dev/` | `GET /test/mapping`, que só existe em dev |
| `Http/EventListener/ExceptionListener.php` | transforma qualquer exceção numa resposta JSON de erro |
| `Http/Request/JsonBody.php` | lê o corpo JSON com tipos garantidos |
| `ExternalServices/TmdbApiService.php` | o adaptador do TMDB |
| `Security/` | `EmailVerifier`, `PasswordResetManager`, `RefreshTokenRevoker` (adaptadores das portas de autenticação) e `UserCheckerAuthLogin` (bloqueia o login de quem não verificou o email) |
| `Persistence/Repository/` | os repositórios Doctrine |
| `Persistence/Doctrine/Mapping/` | o mapeamento XML das entidades |
| `Image/GdImageProcessor.php` | recompressão de JPEG com GD |
| `DependencyInjection/OutputMapperDiscoveryPass.php` | registra os mapeamentos do auto-mapping na compilação do container |
| `Console/DotenvShowCommand.php` | o comando `dotenv:show` |
| `Form/` | FormTypes da época em que havia telas Twig; sem uso hoje (veja [Decisões e Pendências](Decisões-e-Pendências)) |

## Portas e adaptadores

A Application define **o que** precisa; a Infrastructure define **como**. A ligação fica no `config/services.yaml`, com um alias por porta:

| Porta (quem pede) | Adaptador (quem faz) |
|---|---|
| `Application\Shared\Gateway\MovieDatabaseGatewayInterface` | `Infrastructure\ExternalServices\TmdbApiService` |
| `Application\Image\Port\ImageProcessorInterface` | `Infrastructure\Image\GdImageProcessor` |
| `Application\Authentication\Port\EmailVerificationInterface` | `Infrastructure\Security\EmailVerifier` |
| `Application\Authentication\Port\PasswordResetInterface` | `Infrastructure\Security\PasswordResetManager` |
| `Application\Authentication\Port\RefreshTokenRevokerInterface` | `Infrastructure\Security\RefreshTokenRevoker` |
| `Domain\User\Repository\UserRepositoryInterface` | `Infrastructure\Persistence\Repository\UserRepository` |
| `Domain\Authentication\Repository\ResetPasswordSolicitationRepositoryInterface` | `Infrastructure\Persistence\Repository\ResetPasswordSolicitationRepository` |

As portas devolvem tipos da própria Application (por exemplo `PasswordResetToken` e `ValidatedPasswordResetToken`), nunca classes de bundle. Assim, trocar a biblioteca de troca de senha mexe só no adaptador.

## Por que API Platform, se os controllers são nossos?

O API Platform entra para duas coisas:
1. **declarar as rotas**, com `uriTemplate`, requisitos e nome;
2. **gerar o OpenAPI/Swagger**.

Cada rota é uma classe `EntryPoint` vazia com um atributo `#[ApiResource]` cuja operação aponta, em `controller:`, para o nosso controller. Os *providers* e *processors* do API Platform não são usados:
- o controller recebe a requisição e chama o UseCase;
- a resposta sai pelo [Auto-Mapping](Auto-Mapping);
- o `input:` da operação só documenta o corpo no Swagger.

O ganho é ter rotas e documentação no mesmo lugar, tipadas, com o comportamento inteiramente nosso. Veja o passo a passo em [Ciclo de uma Requisição](Ciclo-de-uma-Requisição).

## Injeção de dependência

- **Autowiring** para tudo em `src/`, exceto entidades, `Kernel.php` e `DependencyInjection/`.
- **Alias** para cada porta, na tabela acima.
- **Argumentos explícitos** só para valores de configuração: o token do TMDB e o remetente dos emails (`app.mailer.sender_address` e `app.mailer.sender_name`).
- O `OutputMapperRegistry` recebe todos os mapeadores com a tag `app.output_mapper`, que o `OutputMapperDiscoveryPass` registra a partir dos atributos `#[AutoMapFromDto]`.
- Os controllers recebem o registry pelo setter `#[Required]` do `OutputMappingTrait`.

## Onde fica o quê

| Quero mudar… | Arquivo |
|---|---|
| uma rota (caminho, requisito, documentação) | `src/Infrastructure/ApiPlatform/<Módulo>/<Funcionalidade>/<Caso>EntryPoint.php` |
| o que um endpoint faz | `src/Application/<Módulo>/UseCase/<Funcionalidade>/<Caso>UseCase.php` |
| as regras de entrada | `src/Application/<Módulo>/DTO/<Funcionalidade>/Request/<Caso>Request.php` |
| os campos de `data` na resposta | `src/Application/<Módulo>/DTO/<Funcionalidade>/Response/<Caso>Response.php` |
| quem pode acessar | `config/packages/security.yaml` (veja [Autenticação e Segurança](Autenticação-e-Segurança)) |
| o formato de um erro | `src/Domain/Exception/*` e `src/Infrastructure/Http/EventListener/ExceptionListener.php` |
| a chamada ao TMDB | `src/Infrastructure/ExternalServices/TmdbApiService.php` (e a porta, se a assinatura mudar) |
| o texto de um email | `templates/registration/*.html.twig` e `templates/reset_password/email.html.twig` |
| uma tabela do banco | `src/Infrastructure/Persistence/Doctrine/Mapping/**.orm.xml` e uma migration nova |
| uma variável de ambiente | `.env*`, cofres em `config/secrets/` e `compose*.yaml` (veja [Configuração e Segredos](Configuração-e-Segredos)) |

> [!IMPORTANT]
> 🔀 **Gitflow:** qualquer linha desta tabela é mudança de código. Antes de abrir o arquivo, abra o branch: `git flow feature start <nome>` (ou `bugfix`), a partir do `develop` atualizado.
