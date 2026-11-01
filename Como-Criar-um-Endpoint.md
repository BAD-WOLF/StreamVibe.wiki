O passo a passo para criar uma rota nova do jeito do projeto: as mesmas peças, nos mesmos lugares e com os mesmos nomes de todas as outras. O exemplo é uma rota que já existe e é pequena e completa: **`GET /{_locale}/api/person/{personId}/external/ids`** (`GetPersonExternalIds`). Ao lado de cada passo há o que muda no exercício do [Comece Aqui](Comece-Aqui), o `GET /movies/upcoming`.

Antes de começar, leia [Filosofia do Projeto](Filosofia-do-Projeto), [Arquitetura](Arquitetura) e [Ciclo de uma Requisição](Ciclo-de-uma-Requisição). Esta página supõe as três.

## 0. Abra o branch

```bash
git checkout develop && git pull origin develop
git flow feature start person-external-ids
```

> [!IMPORTANT]
> 🔀 **Gitflow:** antes do primeiro arquivo, o branch. Rota nova é `feature/`; correção numa rota que ainda não chegou à produção é `bugfix/`; correção numa rota que **já está** em produção é `hotfix/` (a partir do `master`). Veja [Git e Contribuição](Git-e-Contribuição).

## 1. Escolha os nomes

Tudo deriva do nome do caso de uso: verbo + coisa, em inglês.

| Peça | Padrão | Exemplo | Exercício |
|---|---|---|---|
| caso de uso | `<Caso>` | `GetPersonExternalIds` | `GetUpcomingMovies` |
| módulo / funcionalidade | `<Módulo>/<Funcionalidade>` | `Person/ExternalIds` | `Movie/Upcoming` |
| caminho | `/{_locale}/api/...` | `/person/{personId}/external/ids` | `/movies/upcoming` |
| nome da rota | `<método>_<coisa>`, em snake_case | `get_person_external_ids` | `get_upcoming_movies` (como `get_now_playing_movies`) |
| `operationId` | PascalCase | `GetPersonExternalIds` | `GetMovieUpcoming` (como `GetMovieNowPlaying`) |
| tag do Swagger | a do módulo | `People` | `Movies` |

Na dúvida, **copie o vizinho mais parecido**: para o exercício, o `NowPlaying` (lista paginada com `page` e `language`).

Ao fim, a funcionalidade terá exatamente estes arquivos:

| Peça | Arquivo |
|---|---|
| entrada | `src/Application/Person/DTO/ExternalIds/Request/GetPersonExternalIdsRequest.php` |
| saída | `src/Application/Person/DTO/ExternalIds/Response/GetPersonExternalIdsResponse.php` |
| caso de uso | `src/Application/Person/UseCase/ExternalIds/GetPersonExternalIdsUseCase.php` |
| controller | `src/Infrastructure/Http/Controller/Person/ExternalIds/GetPersonExternalIdsController.php` |
| rota + Swagger | `src/Infrastructure/ApiPlatform/Person/ExternalIds/GetPersonExternalIdsEntryPoint.php` |
| corpo de sucesso | `src/Infrastructure/ApiPlatform/Person/ExternalIds/Model/GetPersonExternalIdsOutput.php` |
| teste de API | `tests/Application/Api/Person/PersonApiTest.php` (um caso novo no arquivo do módulo) |

## 2. Se precisar de dado novo do TMDB: a porta

Se a rota usa uma chamada ao TMDB que a porta ainda não tem:

1. **Declare o método na porta** `src/Application/Shared/Gateway/MovieDatabaseGatewayInterface.php`, no formato dos vizinhos: devolve `array<string, mixed>` (o JSON do TMDB) e recebe `?string $language = null` se o conteúdo tem idioma.
2. **Implemente no adaptador** `src/Infrastructure/ExternalServices/TmdbApiService.php` com `requestJson()`. Num recurso único, passe `$resource` e `$identifier`, para que o 404 do TMDB vire `BusinessLogicException::notFound()`:
   ```php
   public function getPersonExternalIds(int $personId): array {
       return $this->requestJson(
           "/person/{$personId}/external_ids",
           [],
           'Person',
           $personId,
       );
   }
   ```
3. **Teste sem rede** em `tests/Unit/Infrastructure/ExternalServices/TmdbApiServiceTest.php`, com `MockHttpClient`.

**No exercício:** o adaptador já tem um `getUpcoming()`, sem uso e fora da porta. Declare na porta `getUpcomingMovies(int $page = 1, ?string $language = null): array`, espelhando o `getNowPlayingMovies`, e renomeie o método do adaptador para casar. O TMDB chama a lista de `/movie/upcoming`.

## 3. O Request DTO (entrada e regras)

`src/Application/<Módulo>/DTO/<Funcionalidade>/Request/<Caso>Request.php`. As regras de validação ficam na propriedade; veja [Validação](Validação).

```php
<?php

declare(strict_types = 1);

namespace App\Application\Person\DTO\ExternalIds\Request;

use Symfony\Component\Validator\Constraints as Assert;

/**
 * Entrada do GetPersonExternalIdsUseCase: o id da pessoa no TMDB.
 */
final class GetPersonExternalIdsRequest {
    /**
     * @param int $personId
     */
    public function __construct(
        #[Assert\NotBlank(message: 'Person ID cannot be blank')]
        #[
            Assert\Range(
                notInRangeMessage: "Person ID must be between {{ min }} and {{ max }}",
                min: 1,
                max: 999999999,
            ),
        ]
        public private(set) int $personId {
            /**
             * @return int
             */ get => $this->personId;
        },
    ) {
    }
}
```

**No exercício:** igual ao `GetNowPlayingMoviesRequest` (`page` de 1 a 500 e `#[LanguageCode]` no `language`).

## 4. O Response DTO (o `data` do JSON)

`src/Application/<Módulo>/DTO/<Funcionalidade>/Response/<Caso>Response.php`. **As propriedades públicas são o `data`**; veja [Auto-Mapping](Auto-Mapping) e [Convenções de Código](Convenções-de-Código#response).

Versão resumida do real; o arquivo completo tem os dez ids externos:

```php
final class GetPersonExternalIdsResponse {
    /**
     * @param int         $personId
     * @param string|null $imdb_id  ex.: "nm0000093"
     * @param string|null $message
     */
    public function __construct(
        #[SerializedName('person_id')]                    // campo nosso: camelCase + SerializedName
        public private(set) int $personId {
            /**
             * @return int
             */ get => $this->personId;
        },
        public private(set) ?string $imdb_id = null {      // campo do TMDB: o nome do TMDB
            /**
             * @return string|null
             */ get => $this->imdb_id;
        },
        #[Ignore]                                         // a mensagem vai no envelope, fora de data
        public private(set) ?string $message = null {
            /**
             * @return string|null
             */ get => $this->message;
        },
    ) {
    }

    /**
     * @param int                  $personId
     * @param array<string, mixed> $externalIds resposta do TMDB
     * @param string|null          $message
     *
     * @return self
     */
    public static function success(int $personId, array $externalIds, ?string $message = null): self {
        return new self(
            personId: $personId,
            imdb_id: $externalIds['imdb_id'] ?? null,
            message: $message,
        );
    }
}
```

**No exercício:** `final class GetUpcomingMoviesResponse extends PaginatedMovieListResponse`, com o `success(...)` igual ao do `GetNowPlayingMoviesResponse`. O formato da lista (`movies` mais a paginação achatada) vem pronto da base.

## 5. O caso de uso

`src/Application/<Módulo>/UseCase/<Funcionalidade>/<Caso>UseCase.php`. Um método público, `execute()`. Valida primeiro, depois trabalha, sem `try/catch`: as exceções de domínio sobem.

```php
final readonly class GetPersonExternalIdsUseCase {
    public function __construct(
        private MovieDatabaseGatewayInterface $movieDatabaseGateway,
        private RequestValidator $requestValidator,
        private LoggerInterface $logger,
        private TranslatorInterface $translator,
    ) {
    }

    /**
     * @throws \App\Domain\Exception\UserValidationException
     * @throws \App\Domain\Exception\BusinessLogicException
     * @throws \App\Domain\Exception\ExternalServiceException
     */
    public function execute(GetPersonExternalIdsRequest $request): GetPersonExternalIdsResponse {
        $this->requestValidator->validate(
            $request,
            'person_external_ids_request',
            ['person_id' => $request->personId],
        );

        $externalIds = $this->movieDatabaseGateway->getPersonExternalIds($request->personId);

        if (!isset($externalIds['id'])) {
            throw BusinessLogicException::notFound('Person', $request->personId);
        }

        $this->logger->info('Person external IDs retrieved successfully', [
            'person_id' => $request->personId,
        ]);

        return GetPersonExternalIdsResponse::success(
            personId: (int) $externalIds['id'],
            externalIds: $externalIds,
            message: $this->translator->trans('Person external IDs retrieved successfully'),
        );
    }
}
```

- **Depende de portas**, nunca do `TmdbApiService` concreto.
- **Toda mensagem passa pelo tradutor**, e a chave é a própria frase em inglês.
- **Log com contexto em array.**
- **Dono ou admin?** Se a rota mostra dados de um usuário específico, a checagem fica **aqui** (veja [Autenticação e Segurança](Autenticação-e-Segurança#dono-ou-administrador)).

**No exercício:** igual ao `GetNowPlayingMoviesUseCase`, com o `MovieListItemMapper::mapPage()`.

## 6. O controller

`src/Infrastructure/Http/Controller/<Módulo>/<Funcionalidade>/<Caso>Controller.php`. Lê a requisição, monta o Request DTO, chama o caso de uso e devolve pelo auto-mapping. Nada além disso.

```php
#[AsController]
final class GetPersonExternalIdsController extends AbstractController
{
    use OutputMappingTrait;

    /**
     * @param \App\Application\Person\UseCase\ExternalIds\GetPersonExternalIdsUseCase $getPersonExternalIdsUseCase
     */
    public function __construct(
        private readonly GetPersonExternalIdsUseCase $getPersonExternalIdsUseCase,
    ) {}

    public function __invoke(int $personId): JsonResponse
    {
        $response = $this->getPersonExternalIdsUseCase->execute(
            new GetPersonExternalIdsRequest(
                personId: $personId,
            ),
        );

        return $this->mapToJsonResponse(dto: $response, status: 200);
    }
}
```

- **Sem `#[Route]`:** a rota vem da EntryPoint.
- **Sem `try/catch` e sem validação.**
- **Parâmetro de caminho** entra tipado no `__invoke`; **query**, por `$request->query->getInt()` e `->get()`; **corpo JSON**, sempre por `JsonBody::fromRequest($request)`.

## 7. A EntryPoint e o Output

### EntryPoint (rota + Swagger)

`src/Infrastructure/ApiPlatform/<Módulo>/<Funcionalidade>/<Caso>EntryPoint.php`: uma classe **vazia** que só declara a rota e a documentação. **Documente todas as respostas que a rota pode dar**, com o `type` e a mensagem reais: é o que o cliente lê.

```php
#[
    ApiResource(
        operations: [
            new Get(
                uriTemplate: '/person/{personId}/external/ids',
                requirements: [
                    'personId' => RouteRequirement::INTEGER,
                ],
                status: 200,
                controller: GetPersonExternalIdsController::class,
                openapi: new Operation(
                    operationId: 'GetPersonExternalIds',
                    tags: ['People'],
                    responses: [
                        200 => new Response(description: 'OK — external IDs of the person'),
                        400 => new Response(
                            description: 'Bad Request — personId out of range',
                            content: new ErrorResponseSchema(
                                type: 'user_validation_error',
                                message: 'Multiple validation errors occurred',
                                errors: ['Person_id: Person ID must be between 1 and 999999999'],
                            ),
                        ),
                        401 => new Response(
                            description: 'Unauthorized — JWT missing, invalid or expired',
                            content: new UnauthorizedSchema(),
                        ),
                        404 => new Response(
                            description: 'Not Found — the person does not exist on TMDB',
                            content: new ErrorResponseSchema(
                                type: 'business_logic_error',
                                message: 'Person with identifier "999999999" not found',
                            ),
                        ),
                        502 => new Response(
                            description: 'Bad Gateway — TMDB answered with an error or with an invalid body',
                            content: new ErrorResponseSchema(
                                type: 'external_service_error',
                                message: 'External service temporarily unavailable. Please try again later.',
                            ),
                        ),
                        503 => new Response(
                            description: 'Service Unavailable — TMDB unreachable or its rate limit was reached',
                            content: new ErrorResponseSchema(
                                type: 'external_service_error',
                                message: 'External service temporarily unavailable. Please try again later.',
                            ),
                        ),
                    ],
                    summary: 'Get person external IDs',
                    description: 'Retrieves the IDs of a person on other sites (IMDb, Wikidata, Facebook, Instagram, TikTok, X/Twitter, YouTube). Missing IDs come as null.',
                    parameters: [
                        new Parameter(
                            name: '_locale',
                            in: 'path',
                            description: ParameterSchema::LOCALE_DESCRIPTION,
                            required: true,
                            schema: ParameterSchema::LOCALE,
                        ),
                        new Parameter(
                            name: 'personId',
                            in: 'path',
                            description: 'TMDB ID of the person',
                            required: true,
                            schema: ParameterSchema::TMDB_ID,
                        ),
                    ],
                ),
                output: GetPersonExternalIdsOutput::class,
                errors: [],
                name: 'get_person_external_ids',
            ),
        ],
        formats: ['json' => ['application/json']],
    ),
]
final class GetPersonExternalIdsEntryPoint {
}
```

- **Requisitos de rota:** `RouteRequirement::INTEGER` para ids (nunca `\d+`) e `PATH_SEGMENT` para nomes de arquivo.
- **Parâmetros:** use as constantes de `ParameterSchema` (`LOCALE`, `TMDB_ID`, `USER_ID`, `PAGE`, `LANGUAGE`) para o Swagger bater com as regras do DTO.
- **Rota com corpo** (POST): acrescente `input: <Caso>Request::class`. O Swagger documenta o corpo a partir do próprio Request DTO.
- **O docblock da classe também vai para o Swagger**, como descrição dos schemas da rota, com as `NOTA`s e tudo. É uma pendência conhecida (veja [Decisões e Pendências](Decisões-e-Pendências)). Até ela ser resolvida, siga o padrão dos vizinhos.

### Output (corpo de sucesso)

`src/Infrastructure/ApiPlatform/<Módulo>/<Funcionalidade>/Model/<Caso>Output.php`. Sempre esta forma; só mudam os nomes:

```php
#[AutoMapFromDto(GetPersonExternalIdsResponse::class)]
final readonly class GetPersonExternalIdsOutput {
    /**
     * Sempre true nesta classe (erros saem do ExceptionListener).
     */
    public bool $success;

    /**
     * @param \App\Application\Person\DTO\ExternalIds\Response\GetPersonExternalIdsResponse $data
     * @param string|null                                                                   $message
     */
    public function __construct(
        public GetPersonExternalIdsResponse $data,
        public ?string $message = null,
    ) {
        $this->success = true;
    }
}
```

Ele **precisa** estar numa pasta `Model/`: é lá que o compiler pass procura. Sem ele, a rota responde 500 com "No mapper registered".

## 8. Teste, e rode as suítes

1. **Teste de API** em `tests/Application/Api/<Módulo>/<Módulo>ApiTest.php`: sucesso (conferindo as chaves de `data`), validação (400), não encontrado (404) e, se fizer sentido, o caminho fora do intervalo. Molde e helpers em [Testes](Testes#escrever-um-teste).
2. **Segurança:** acrescente a rota ao `protectedRouteProvider` do `ApiAccessControlTest`. Se ela tiver de ser **pública**, ajuste o `access_control` do `config/packages/security.yaml` **e** o `publicRouteProvider` (veja [Autenticação e Segurança](Autenticação-e-Segurança)).
3. **Contrato:** se a rota não depende do TMDB, um caso no `OpenApiContractTest`.
4. **Rode tudo, uma suíte de cada vez:** `./run-tests.sh all`.
5. **Confira com os olhos:**
   - `docker compose exec app php bin/console debug:router get_person_external_ids` mostra a rota;
   - `GET http://localhost:8000/test/mapping` mostra o mapeamento (só em dev);
   - o Swagger (<http://localhost:8000/pt_BR/api/docs>) mostra os parâmetros, a resposta e os erros;
   - a resposta real, com token, bate com o Swagger.

## 9. Atualize a wiki

- **[Referência da API](Referência-da-API):** é gerada do OpenAPI. Com o dev de pé:
  ```bash
  # na raiz do backend
  docker compose exec -T app php bin/console api:openapi:export > /tmp/openapi.json
  # na raiz da wiki
  python3 ferramentas/gerar_referencia_api.py /tmp/openapi.json
  ```
- **A página da funcionalidade** ([Filmes e Pessoas](Filmes-e-Pessoas), [Imagens](Imagens)…): a tabela de endpoints e o que mais mudou.
- **Mudou o contrato de uma rota existente?** Registre no [Histórico de Mudanças](Histórico-de-Mudanças) e avise o [Frontend](Frontend).

> [!IMPORTANT]
> 🔀 **Gitflow:** a wiki é outro repositório, com o próprio Gitflow. Abra nela uma feature com o mesmo nome (`git flow feature start person-external-ids`) e publique a documentação quando o código chegar ao ambiente correspondente (veja [Git e Contribuição](Git-e-Contribuição#a-wiki-também-segue-o-fluxo)).

## 10. Abra o pull request

```bash
git flow feature publish person-external-ids
```

No GitHub: PR de `feature/person-external-ids` para o **`develop`**, com o checklist de [Git e Contribuição](Git-e-Contribuição#pull-request-o-checklist). O CI roda no PR; depois do verde e da revisão, o merge publica no ambiente develop.

## Checklist final

- [ ] O branch é `feature/…` (ou `bugfix/…`), aberto pelo `git flow`, a partir do `develop` atualizado.
- [ ] As sete peças existem, com nomes e pastas espelhados.
- [ ] O controller não tem `#[Route]`, `try/catch` nem validação.
- [ ] O caso de uso valida primeiro, depende só de portas e traduz as mensagens.
- [ ] O `data` do JSON é exatamente o que o Response DTO expõe, sem campo repetido.
- [ ] A EntryPoint documenta todas as respostas, com `type` e mensagem reais.
- [ ] Há teste de API, a rota está no `ApiAccessControlTest`, e `./run-tests.sh all` passa.
- [ ] Cada arquivo tem docblock em português; mudança relevante tem `NOTA (mês/ano)`.
- [ ] A Referência da API e a página da funcionalidade foram atualizadas.
- [ ] O PR é para o `develop`.
