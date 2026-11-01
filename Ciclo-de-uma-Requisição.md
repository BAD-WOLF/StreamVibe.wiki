Uma requisição real, do navegador ao JSON, arquivo por arquivo. Abra cada arquivo citado enquanto lê: depois desta página você reconhece a forma de **todos** os endpoints, porque eles são espelhados.

A requisição:

```http
GET /pt_BR/api/movies/popular?page=2&language=pt-BR
Authorization: Bearer eyJ...
```

```mermaid
sequenceDiagram
    autonumber
    participant C as Cliente
    participant S as Symfony (rota + firewall)
    participant CT as GetPopularMoviesController
    participant UC as GetPopularMoviesUseCase
    participant V as RequestValidator
    participant G as TmdbApiService (porta do TMDB)
    participant M as MovieListItemMapper
    participant O as OutputMapperRegistry
    C->>S: GET /pt_BR/api/movies/popular?page=2&language=pt-BR
    S->>S: casa a rota do EntryPoint e confere o JWT (firewall "api")
    S->>CT: __invoke(Request)
    CT->>UC: execute(new GetPopularMoviesRequest(page: 2, language: "pt-BR"))
    UC->>V: validate(request)
    UC->>G: getPopularMovies(page: 2, language: "pt-BR")
    G-->>UC: array do TMDB
    UC->>M: mapPage(array)
    M-->>UC: MovieListPage (MovieListItem[] + paginação)
    UC-->>CT: GetPopularMoviesResponse
    CT->>O: mapToJsonResponse(response)
    O-->>C: 200 {"success": true, "data": {...}, "message": "..."}
```

## 1. A rota existe por causa de um EntryPoint

`src/Infrastructure/ApiPlatform/Movie/Popular/GetPopularMoviesEntryPoint.php`

É uma classe **vazia** com um atributo `#[ApiResource]`. A operação `new Get(...)` declara:
- `uriTemplate: '/movies/popular'`. O prefixo `/{_locale}/api` vem de `config/routes/api_platform.yaml`, com `_locale` restrito a `en|pt_BR|es`;
- `controller: GetPopularMoviesController::class`, quem atende;
- `openapi: new Operation(...)`: operationId, resumo, parâmetros (`_locale`, `page`, `language`) e as respostas de erro documentadas;
- `output: GetPopularMoviesOutput::class`, o corpo de sucesso que o Swagger mostra.

## 2. O firewall decide se pode entrar

`config/packages/security.yaml`: o caminho casa com o firewall `api` (`^/[a-z]{2}(_[A-Z]{2})?/api`), que exige JWT. Como `/movies/popular` não está na lista de rotas públicas do `access_control`, sem um token válido a resposta é **401** e o controller nem roda. Veja [Autenticação e Segurança](Autenticação-e-Segurança).

## 3. O controller só traduz HTTP para o caso de uso

`src/Infrastructure/Http/Controller/Movie/Popular/GetPopularMoviesController.php`

```php
public function __invoke(Request $request): JsonResponse
{
    $response = $this->getPopularMoviesUseCase->execute(
        new GetPopularMoviesRequest(
            page: $request->query->getInt("page", 1),
            language: $request->query->get("language") ?: null,
        ),
    );

    return $this->mapToJsonResponse(dto: $response, status: 200);
}
```

- **Não valida nada**: valida o caso de uso.
- **Não tem `try/catch`**: erro é exceção, e quem responde é o `ExceptionListener` (passo 8).
- **Não monta JSON à mão**: `mapToJsonResponse()` vem do `OutputMappingTrait` (passo 7).

## 4. O Request DTO carrega a entrada e as regras

`src/Application/Movie/DTO/Popular/Request/GetPopularMoviesRequest.php`

As propriedades têm as constraints do Symfony Validator:
- `page` entre 1 e 500;
- `language` com a regra `LanguageCode` (`pt`, `pt-BR`…).

O mesmo DTO aparece como `input:` nas EntryPoints com corpo, ou seja, **as mesmas regras validam e documentam**. Veja [Validação](Validação).

## 5. O UseCase faz o trabalho

`src/Application/Movie/UseCase/Popular/GetPopularMoviesUseCase.php`

```php
public function execute(GetPopularMoviesRequest $request): GetPopularMoviesResponse {
    $this->requestValidator->validate($request, 'movie_popular_request', ['page' => $request->page]);

    $result = $this->movieDatabaseGateway->getPopularMovies(page: $request->page, language: $request->language);

    $list = $this->movieListItemMapper->mapPage($result, $request->page, 'TMDB Popular API', ['page' => $request->page]);

    return GetPopularMoviesResponse::success(
        movies: $list->movies,
        page: $list->page,
        totalPages: $list->totalPages,
        totalResults: $list->totalResults,
        message: $this->translator->trans('Popular movies retrieved successfully'),
    );
}
```

1. **Valida.** Se falhar, `RequestValidator` lança `UserValidationException` e a resposta é 400 com as mensagens.
2. **Chama a porta** `MovieDatabaseGatewayInterface`, sem saber que do outro lado está o TMDB.
3. **Transforma** o array cru em objetos tipados: `MovieListItemMapper` gera `MovieListItem`, com os campos calculados `poster_url`, `release_year` e `rating_percentage`.
4. **Devolve o Response DTO** pelo construtor nomeado `success()`.

## 6. O adaptador fala com o TMDB

`src/Infrastructure/ExternalServices/TmdbApiService.php`

`getPopularMovies()` chama `GET https://api.themoviedb.org/3/movie/popular?page=2&language=pt-BR` com `Authorization: Bearer <TMDB_TOKEN>`. Qualquer falha do HttpClient vira exceção de domínio:
- 404 → `BusinessLogicException` (404);
- 401/403 → `ExternalServiceException` (502);
- 429 → 503 com `Retry-After`;
- rede fora do ar → 503.

Veja [Filmes e Pessoas](Filmes-e-Pessoas).

## 7. O Response DTO vira o corpo pelo auto-mapping

`src/Application/Movie/DTO/Popular/Response/GetPopularMoviesResponse.php` → `src/Infrastructure/ApiPlatform/Movie/Popular/Model/GetPopularMoviesOutput.php`

O Output é marcado com `#[AutoMapFromDto(GetPopularMoviesResponse::class)]`. O `mapToJsonResponse()` pede ao `OutputMapperRegistry` o Output do DTO, coloca o DTO inteiro em `data` e a mensagem em `message`, e serializa:

```json
{
  "success": true,
  "data": {
    "movies": [{ "id": 550, "title": "...", "poster_url": "https://image.tmdb.org/t/p/w500/...", "release_year": 1999, "rating_percentage": 84 }],
    "current_page": 2,
    "total_pages": 500,
    "total_results": 10000,
    "has_next": true,
    "has_previous": true,
    "next_page": 3,
    "previous_page": 1
  },
  "message": "Popular movies retrieved successfully"
}
```

Os nomes em snake_case vêm do `#[SerializedName]` nas propriedades do DTO; a regra está em [Convenções de Código](Convenções-de-Código). Os detalhes do mapeamento estão em [Auto-Mapping](Auto-Mapping).

## 8. Se algo der errado no caminho

Qualquer exceção que escapar (validação, TMDB, não encontrado) chega ao `src/Infrastructure/Http/EventListener/ExceptionListener.php`. Para rotas da API, ele responde no formato padrão, com o status certo:

```json
{ "success": false, "error": { "type": "user_validation_error", "message": "Multiple validation errors occurred", "errors": ["Page: Page must be between 1 and 500"] } }
```

Veja [Tratamento de Erros](Tratamento-de-Erros).

## O mesmo desenho, em todo lugar

| Passo | Peça | Padrão do caminho |
|---|---|---|
| 1 | EntryPoint | `Infrastructure/ApiPlatform/<Módulo>/<Funcionalidade>/<Caso>EntryPoint.php` |
| 3 | Controller | `Infrastructure/Http/Controller/<Módulo>/<Funcionalidade>/<Caso>Controller.php` |
| 4 | Request DTO | `Application/<Módulo>/DTO/<Funcionalidade>/Request/<Caso>Request.php` |
| 5 | UseCase | `Application/<Módulo>/UseCase/<Funcionalidade>/<Caso>UseCase.php` |
| 6 | Porta e adaptador | `Application/.../Gateway` ou `Port` → `Infrastructure/...` |
| 7 | Response DTO e Output | `Application/<Módulo>/DTO/<Funcionalidade>/Response/<Caso>Response.php` e `Infrastructure/ApiPlatform/<Módulo>/<Funcionalidade>/Model/<Caso>Output.php` |

Para criar um endpoint seguindo esse desenho, siga [Como Criar um Endpoint](Como-Criar-um-Endpoint).
