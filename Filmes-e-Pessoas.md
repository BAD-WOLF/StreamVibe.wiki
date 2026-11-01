O catálogo de filmes e de pessoas (elenco e equipe) vem do [TMDB](https://www.themoviedb.org/), consultado **na hora**. Nada disso fica no nosso banco, e não há cache: cada requisição vira uma chamada ao TMDB.

## Como uma rota de catálogo funciona

```mermaid
flowchart LR
    C["Controller<br/>lê caminho e query"] --> UC["UseCase<br/>valida o Request DTO"]
    UC --> P["MovieDatabaseGatewayInterface<br/>(a porta)"]
    P -. implementada por .-> T["TmdbApiService<br/>(o adaptador)"]
    T -- "GET api.themoviedb.org/3/...<br/>Authorization: Bearer TMDB_TOKEN" --> TMDB[("TMDB")]
    UC --> R["Response DTO<br/>campos do TMDB + campos calculados"]
```

1. O **controller** monta o Request DTO com o que veio no caminho e na query.
2. O **caso de uso** valida o DTO e chama a **porta** `MovieDatabaseGatewayInterface` (`src/Application/Shared/Gateway/`).
3. O **adaptador** `TmdbApiService` (`src/Infrastructure/ExternalServices/`) faz o GET no TMDB com o `TMDB_TOKEN` e devolve o JSON do TMDB como array. Ele é o único lugar do projeto que conhece o HttpClient.
4. O caso de uso transforma o array no Response DTO, acrescentando os campos calculados (URLs prontas das imagens, ano, porcentagem da nota…).

O passo a passo de uma dessas rotas, arquivo por arquivo, está em [Ciclo de uma Requisição](Ciclo-de-uma-Requisição).

## Os endpoints

Todos exigem JWT (🔒). Entradas, saídas e erros completos estão na [Referência da API](Referência-da-API).

### Listas de filmes

| Rota (`/{locale}/api…`) | Chama no TMDB | Parâmetros |
|---|---|---|
| `GET /movies/popular` | `/movie/popular` | `page`, `language` |
| `GET /movies/top-rated` | `/movie/top_rated` | `page`, `language` |
| `GET /movies/now-playing` | `/movie/now_playing` | `page`, `language` |
| `GET /movies/trending/{timeWindow}` | `/trending/movie/{day\|week}` | `timeWindow` no caminho; `page`, `language` |
| `GET /movies/search/{query}/{page}` | `/search/movie` | `query` e `page` no caminho; `include_adult`, `language`, `region`, `year`, `primary_release_year` |
| `GET /movies/{movieId}/similar` | `/movie/{id}/similar` | `page`, `language` |
| `GET /movies/{movieId}/recommendations` | `/movie/{id}/recommendations` | `page`, `language` |

### Um filme

| Rota | Chama no TMDB | Parâmetros |
|---|---|---|
| `GET /movies/{movieId}` | `/movie/{id}` | `language` |
| `GET /movies/{movieId}/credits` | `/movie/{id}/credits` | `language` |
| `GET /movies/{movieId}/images` | `/movie/{id}/images` | `language`: com ele, o TMDB devolve **só** as imagens marcadas com esse idioma |
| `GET /movies/{movieId}/videos` | `/movie/{id}/videos` | `language`: o TMDB devolve só os vídeos nesse idioma; sem ele, `en-US` |

### Pessoas

| Rota | Chama no TMDB | Parâmetros |
|---|---|---|
| `GET /person/{personId}/details` | `/person/{id}` | `language` |
| `GET /person/{personId}/movie/credits` | `/person/{id}/movie_credits` | `language` |
| `GET /person/{personId}/tv/credits` | `/person/{id}/tv_credits` | `language` |
| `GET /person/{personId}/images` | `/person/{id}/images` | — |
| `GET /person/{personId}/external/ids` | `/person/{id}/external_ids` | — |

> [!NOTE]
> Não existem endpoints de **séries**. Do mundo da TV, a API só tem os créditos de TV de uma pessoa. O adaptador também já tem `getUpcoming()`, `getMovieGenres()` e `discoverMovies()`, ainda sem endpoint e fora da porta.

## Os parâmetros

| Parâmetro | Regra | Fora da regra |
|---|---|---|
| `language` (query) | opcional; `^[a-z]{2}(-[A-Z]{2})?$` (`pt`, `pt-BR`, `en-US`), constraint `LanguageCode`. Vai direto ao TMDB | 400 `user_validation_error` |
| `page` (query, ou caminho na busca) | 1 a 500, que é o limite do próprio TMDB; padrão 1 | `0` ou `501` dão 400 `user_validation_error`. Na query, `abc` dá 400 `http_error`; no caminho da busca, `abc` não casa com a rota (404) |
| `movieId` / `personId` (caminho) | a rota aceita até 18 dígitos (`RouteRequirement::INTEGER`) e o DTO aceita de 1 a 999999999 | `0` ou `9999999999` dão 400; um número com mais de 18 dígitos não casa com a rota e dá 404 |
| `timeWindow` (caminho) | `day` ou `week` | outro valor não casa com a rota: 404 |
| `query` (caminho da busca) | 1 a 255 caracteres | vazia (`/movies/search//1`) dá 400 "Required field 'query' is missing" |
| `include_adult` | booleano, padrão `false` | |
| `region` | `^[A-Z]{2}$` (`BR`, `US`) | 400 |
| `year`, `primary_release_year` | 1874 a 2100 | fora da faixa, 400 de validação; não numérico, 400 `http_error` |

> [!IMPORTANT]
> `?language=` (idioma do **conteúdo** do TMDB) é diferente do prefixo da rota (`/pt_BR/api`, idioma das **mensagens** da API). Repare também na grafia: `pt-BR` com hífen na query, `pt_BR` com sublinhado no caminho. Veja [Visão Geral](Visão-Geral#idiomas).

## O formato das listas

As sete listas devolvem o mesmo `data`:

```json
{
  "movies": [ { "id": 550, "title": "Fight Club", "...": "..." } ],
  "current_page": 1,
  "total_pages": 54,
  "total_results": 1066,
  "has_next": true,
  "has_previous": false,
  "next_page": 2,
  "previous_page": null
}
```

- **Paginação achatada**, no mesmo nível de `movies`. `has_next`, `has_previous`, `next_page` e `previous_page` são calculados de `current_page` e `total_pages`.
- O trending acrescenta `time_window`; similares e recomendações acrescentam `movie_id`.
- **O item de filme é o mesmo nas sete listas** (`MovieListItem`). Quem monta é um só, o `MovieListItemMapper` (`src/Application/Movie/Shared/`). Mudou o item? Mudou nas sete.
- A base comum dos DTOs é `PaginatedMovieListResponse`, em `src/Application/Movie/DTO/Shared/Response/`. Cada lista tem DTO e Output próprios, para o espelhamento ficar 1 para 1.

## Os campos calculados

Além dos campos do TMDB (com os nomes do TMDB), a API acrescenta:

| Campo | Onde aparece | O que é |
|---|---|---|
| `poster_url` | listas e detalhes de filme (`w500`); créditos de uma pessoa (`w342`) | URL pronta do pôster no CDN do TMDB |
| `backdrop_url` | listas e detalhes de filme (`w1280`); créditos de uma pessoa (`w780`) | URL pronta da imagem de fundo |
| `thumbnail_url` | listas e detalhes de filme | pôster em `w342` |
| `rating_percentage` | listas, detalhes e créditos | `vote_average` (0 a 10) em porcentagem inteira: 7,8 vira 78 |
| `release_year` / `first_air_year` | listas, detalhes e créditos | o ano da data de lançamento ou da estreia |
| `formatted_overview` | listas | a sinopse cortada em 250 caracteres, com "..." (sem partir acento: usa `mb_substr`) |
| `formatted_runtime` | detalhes do filme | a duração legível: `"2h 16m"`, `"2h"` ou `"45m"` |
| `url_original`, `url_w500`, `url_w780` | imagens do filme | cada imagem em três tamanhos |
| `url_original`, `url_w185`, `url_h632` | imagens da pessoa | cada foto em três tamanhos |
| `youtube_url`, `youtube_embed_url` | vídeos | links do YouTube; `null` quando o vídeo não é do YouTube |
| `trailers`, `teasers`, `clips` | vídeos | `videos` filtrado por tipo (veja a nota abaixo) |
| `profile_url` (`w185`), `profile_large_url` (`w500`), `profile_original_url` | detalhes da pessoa | URLs prontas da foto |
| `age`, `is_alive`, `birth_year`, `death_year` | detalhes da pessoa | calculados de `birthday` e `deathday` |
| `formatted_birth_date`, `formatted_death_date` | detalhes da pessoa | a data por extenso, em inglês: `"December 18, 1963"` |
| `formatted_biography` | detalhes da pessoa | a biografia com quebras de linha normalizadas |
| `gender_display` | detalhes da pessoa | o `gender` do TMDB em texto: `Female`, `Male`, `Non-binary` ou `Not specified` (passa pelo tradutor) |

As URLs são montadas pelo `TmdbImageUrlBuilder` (`https://image.tmdb.org/t/p/{tamanho}{caminho}`). Ele devolve `null` quando o TMDB não tem a imagem. Para baixar a imagem pela nossa própria API, veja [Imagens](Imagens).

> [!NOTE]
> `trailers`, `teasers` e `clips` repetem itens de `videos`, **de propósito**: são o objetivo do endpoint. É a única exceção consciente à regra de não repetir informação no JSON (registrada no `GetMovieVideosResponse`; veja [Decisões e Pendências](Decisões-e-Pendências)).

## Erros do TMDB

O adaptador traduz cada falha do TMDB numa exceção de domínio. Resumo:

| O TMDB… | A API responde |
|---|---|
| não tem o filme ou a pessoa (404) | **404** `business_logic_error`: "Movie with identifier "X" not found" |
| recusou o `TMDB_TOKEN` (401 ou 403) | **502** `external_service_error` |
| está limitando as chamadas (429) | **503**, com `Retry-After` quando o TMDB informa |
| recusou o pedido por outro motivo (outro 4xx) | **400** |
| falhou (5xx), redirecionou ou devolveu algo que não é JSON | **502** |
| não respondeu (DNS, rede, TLS) | **503** |

A tabela completa e a mensagem que o cliente vê estão em [Tratamento de Erros](Tratamento-de-Erros#erros-do-tmdb).

## O token do TMDB

- **Variável:** `TMDB_TOKEN`, o *API Read Access Token* (v4) do TMDB, enviado como `Authorization: Bearer`.
- **Origem:** vem dos cofres (`config/secrets/<ambiente>/`). Em dev e em teste ele já funciona sem nada configurar. Em produção, veja [Configuração e Segredos](Configuração-e-Segredos).
- **Sem token ou com token inválido:** todas as rotas de catálogo respondem **502**.

> [!IMPORTANT]
> 🔀 **Gitflow:** o token do TMDB venceu em produção? A troca é um commit no cofre de prod, e corrige produção: `git flow hotfix start <x.y.z>`, `secrets:set TMDB_TOKEN --env=prod`, `git flow hotfix finish` e push com `--tags`. Não troque o token num commit direto no `master` (veja [Configuração e Segredos](Configuração-e-Segredos#os-cofres-symfony-secrets)).

## Onde está o código

| Peça | Caminho |
|---|---|
| casos de uso | `src/Application/Movie/UseCase/<Funcionalidade>/` e `src/Application/Person/UseCase/<Funcionalidade>/` |
| DTOs | `src/Application/{Movie,Person}/DTO/<Funcionalidade>/{Request,Response}/` |
| item de lista e paginação | `src/Application/Movie/Shared/` (`MovieListItemMapper`, `MovieListPage`) e `src/Application/Movie/DTO/Shared/` |
| porta | `src/Application/Shared/Gateway/MovieDatabaseGatewayInterface.php` |
| adaptador | `src/Infrastructure/ExternalServices/TmdbApiService.php` |
| campos calculados | `src/Application/Shared/` (`TmdbImageUrlBuilder`, `DateYearExtractor`, `RatingPercentageCalculator`) |
| testes de API (vão ao TMDB de verdade) | `tests/Application/Api/Movie/{MovieApiTest,MovieSearchApiTest}.php` e `tests/Application/Api/Person/PersonApiTest.php` |
| testes sem rede | `tests/Unit/Infrastructure/ExternalServices/TmdbApiServiceTest.php` (com `MockHttpClient`) e `tests/Unit/Application/Movie/Shared/MovieListItemMapperTest.php` |

Para criar uma rota nova de catálogo, siga [Como Criar um Endpoint](Como-Criar-um-Endpoint). Para só acrescentar uma chamada ao TMDB, veja a receita [Nova chamada ao TMDB](Receitas#nova-chamada-ao-tmdb).
