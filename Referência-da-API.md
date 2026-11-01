Todos os endpoints da API, gerados do documento OpenAPI que a própria aplicação publica, o mesmo que o Swagger mostra. Os textos de resumo e descrição vêm do Swagger, em inglês, para ficarem idênticos ao contrato.

> [!NOTE]
> Esta página é **gerada** por `ferramentas/gerar_referencia_api.py` (na wiki). Não a edite à mão: mude a EntryPoint no backend e gere a página de novo (veja [Como Criar um Endpoint](Como-Criar-um-Endpoint#9-atualize-a-wiki)).

> [!TIP]
> Com o ambiente de dev de pé, o Swagger interativo fica em <http://localhost:8000/pt_BR/api/docs>, onde dá para chamar cada rota. Para rotas com 🔒, faça o login em `POST /api/login_check`, clique em **Authorize** e cole `Bearer <token>`.

## Regras que valem para todas as rotas

- **Prefixo:** `/{_locale}/api/...`, com `_locale` = `en`, `pt_BR` ou `es`. Qualquer outro valor dá 404. A exceção é o login, em `/api/login_check`, sem locale.
- **Autenticação:** 🔓 = pública; 🔒 = exige `Authorization: Bearer <JWT>`. Detalhes em [Autenticação e Segurança](Autenticação-e-Segurança).
- **Sucesso:** `{"success": true, "data": {...}, "message": "..."}`. Veja [Auto-Mapping](Auto-Mapping).
- **Erro:** `{"success": false, "error": {"type": "...", "message": "...", "errors": [...], "action_required": "..."}}`. `errors` só aparece em erros de validação e `action_required` só quando o cliente tem um próximo passo. Lista completa de `type` em [Tratamento de Erros](Tratamento-de-Erros).
- **Todas as rotas 🔒** também podem responder **401** (`JWT Token not found`, `Expired JWT Token` ou `Invalid JWT Token`, no formato do Lexik: `{"code": 401, "message": "..."}`).
- Os exemplos de resposta mostram a **forma** do JSON: `"string"`, `0` e `true` são só o tipo, não valores reais.

## Índice

- **Login**
  - [`POST /api/login_check`](#post-apilogin_check) — Creates a user token.
- **Conta: cadastro, verificação de email e troca de senha**
  - [`POST /{_locale}/api/register`](#post-_localeapiregister) — Register a new user
  - [`POST /{_locale}/api/resend-verification`](#post-_localeapiresend-verification) — Resend the email confirmation
  - [`POST /{_locale}/api/reset-password`](#post-_localeapireset-password) — Request a password reset link
  - [`POST /{_locale}/api/reset-password/cancel`](#post-_localeapireset-passwordcancel) — Cancel a password reset request
  - [`POST /{_locale}/api/reset-password/confirm`](#post-_localeapireset-passwordconfirm) — Set a new password with a reset token
  - [`GET /{_locale}/api/reset-password/requests/{userId}`](#get-_localeapireset-passwordrequestsuserid) — List the active password reset requests of a user
  - [`GET /{_locale}/api/reset-password/status/{token}`](#get-_localeapireset-passwordstatustoken) — Check a password reset token
  - [`GET /{_locale}/api/verify/email`](#get-_localeapiverifyemail) — Verify the email address (confirmation link)
  - [`GET /{_locale}/api/verify/email/status/{userId}`](#get-_localeapiverifyemailstatususerid) — Check whether an account verified its email
  - [`GET /{_locale}/api/verify/email/validate`](#get-_localeapiverifyemailvalidate) — Check a confirmation link without verifying the email
- **Filmes**
  - [`GET /{_locale}/api/movies/now-playing`](#get-_localeapimoviesnow-playing) — Get now playing movies
  - [`GET /{_locale}/api/movies/popular`](#get-_localeapimoviespopular) — Get popular movies
  - [`GET /{_locale}/api/movies/search/{query}/{page}`](#get-_localeapimoviessearchquerypage) — Search movies by title
  - [`GET /{_locale}/api/movies/top-rated`](#get-_localeapimoviestop-rated) — Get top rated movies
  - [`GET /{_locale}/api/movies/trending/{timeWindow}`](#get-_localeapimoviestrendingtimewindow) — Get trending movies
  - [`GET /{_locale}/api/movies/{movieId}`](#get-_localeapimoviesmovieid) — Get detailed movie information
  - [`GET /{_locale}/api/movies/{movieId}/credits`](#get-_localeapimoviesmovieidcredits) — Get movie credits (cast and crew)
  - [`GET /{_locale}/api/movies/{movieId}/images`](#get-_localeapimoviesmovieidimages) — Get movie images (posters, backdrops, logos)
  - [`GET /{_locale}/api/movies/{movieId}/recommendations`](#get-_localeapimoviesmovieidrecommendations) — Get movie recommendations
  - [`GET /{_locale}/api/movies/{movieId}/similar`](#get-_localeapimoviesmovieidsimilar) — Get similar movies
  - [`GET /{_locale}/api/movies/{movieId}/videos`](#get-_localeapimoviesmovieidvideos) — Get movie videos (trailers, teasers, clips)
- **Pessoas**
  - [`GET /{_locale}/api/person/{personId}/details`](#get-_localeapipersonpersoniddetails) — Get person details
  - [`GET /{_locale}/api/person/{personId}/external/ids`](#get-_localeapipersonpersonidexternalids) — Get person external IDs
  - [`GET /{_locale}/api/person/{personId}/images`](#get-_localeapipersonpersonidimages) — Get person images
  - [`GET /{_locale}/api/person/{personId}/movie/credits`](#get-_localeapipersonpersonidmoviecredits) — Get person movie credits
  - [`GET /{_locale}/api/person/{personId}/tv/credits`](#get-_localeapipersonpersonidtvcredits) — Get person TV credits
- **Imagens**
  - [`GET /{_locale}/api/image/{endpoint}`](#get-_localeapiimageendpoint) — Get a TMDB image in its original size
  - [`GET /{_locale}/api/image/{size}/{endpoint}`](#get-_localeapiimagesizeendpoint) — Get a TMDB image in a given size
  - [`GET /{_locale}/api/images/info/{endpoint}`](#get-_localeapiimagesinfoendpoint) — Get image information
  - [`GET /{_locale}/api/images/sizes`](#get-_localeapiimagessizes) — List supported image sizes and formats
  - [`POST /{_locale}/api/token/refresh`](#post-_localeapitokenrefresh) — renova o JWT (fora do Swagger)

## Login

### `POST /api/login_check`

**Creates a user token.** · operationId `login_check_post` · 🔓 pública

Corpo (JSON):

| Campo | Tipo | Obrigatório | Regras |
|---|---|---|---|
| `email` | string | sim |  |
| `password` | string | sim |  |

Resposta **200** — User token created

```json
{
  "token": "string"
}
```

[↑ índice](#índice)

## Conta: cadastro, verificação de email e troca de senha

### `POST /{_locale}/api/register`

**Register a new user** · operationId `registerUser` · 🔓 pública

Creates an unverified account and sends the email with the confirmation link (GET /verify/email). The account can log in only after the email is confirmed.

Corpo (JSON):

| Campo | Tipo | Obrigatório | Regras |
|---|---|---|---|
| `email` | string | sim | máx. 180 caracteres; formato email |
| `password` | string | sim | mín. 12 caracteres; máx. 4096 caracteres |
| `agreeTerms` | boolean | não | precisa ser `true` |

Resposta **201** — Created — account created and confirmation email sent. Registering again an email whose account is not verified yet only resends the email (same answer, no second account).

```json
{
  "success": true,
  "data": {
    "user_id": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid fields (email, password rules, terms not accepted) or a body that is not a JSON object |
| 409 | `user_already_exists_error` | Conflict — the email belongs to an account that is already verified |
| 503 | `email_delivery_error` | Service Unavailable — the confirmation email could not be sent (the account is created; ask for a new email with POST /resend-verification) |

[↑ índice](#índice)

### `POST /{_locale}/api/resend-verification`

**Resend the email confirmation** · operationId `ResendVerificationEmail` · 🔓 pública

Sends again the email with the confirmation link of an account that is not verified yet. The previous links keep working until they expire.

Corpo (JSON):

| Campo | Tipo | Obrigatório | Regras |
|---|---|---|---|
| `email` | string | sim | máx. 180 caracteres; formato email |

Resposta **200** — OK — email_sent is true when the email was sent, and false when no account uses this email (generic message, so the answer does not tell whether the email is registered)

```json
{
  "success": true,
  "data": {
    "email_sent": true
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid email or a body that is not a JSON object |
| 409 | `user_already_exists_error` | Conflict — the account is already verified |
| 503 | `email_delivery_error` | Service Unavailable — the email could not be sent |

[↑ índice](#índice)

### `POST /{_locale}/api/reset-password`

**Request a password reset link** · operationId `ResetPasswordSolicitation` · 🔓 pública

Sends an email with the link to set a new password (the link opens the frontend, which then calls GET /reset-password/status/{token} and POST /reset-password/confirm).

Corpo (JSON):

| Campo | Tipo | Obrigatório | Regras |
|---|---|---|---|
| `email` | string | sim | máx. 180 caracteres; formato email |

Resposta **200** — OK — email_sent true: link sent (expires_at is its expiration); email_sent false with expires_at: a valid link was already sent (no new email); email_sent false without expires_at: no account uses this email (generic message)

```json
{
  "success": true,
  "data": {
    "email_sent": true,
    "expires_at": "2026-01-01T00:00:00+00:00"
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid email or a body that is not a JSON object |
| 403 | `user_not_verified_error` | Forbidden — the account has not verified its email yet |
| 429 | `rate_limit_exceeded_error` | Too Many Requests — a link was requested moments ago (the Retry-After header tells how many seconds to wait) |
| 503 | `email_delivery_error` | Service Unavailable — the email could not be sent (no link is left behind) |

[↑ índice](#índice)

### `POST /{_locale}/api/reset-password/cancel`

**Cancel a password reset request** · operationId `CancelResetPassword` · 🔓 pública

Cancels the password reset request of the token (e.g. "I did not ask for this" in the email).

Corpo (JSON):

| Campo | Tipo | Obrigatório | Regras |
|---|---|---|---|
| `token` | string | sim |  |

Resposta **200** — OK — the link no longer works

```json
{
  "success": true,
  "data": {
    "cancelled": true
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — missing token or a body that is not a JSON object |
| 404 | `reset_token_not_found_error` | Not Found — no valid request for this token (unknown, expired, already used or already cancelled) |

[↑ índice](#índice)

### `POST /{_locale}/api/reset-password/confirm`

**Set a new password with a reset token** · operationId `ConfirmPasswordReset` · 🔓 pública

Sets the new password of the account of the token (the token comes in the link of POST /reset-password). The token can be used once.

Corpo (JSON):

| Campo | Tipo | Obrigatório | Regras |
|---|---|---|---|
| `token` | string | sim |  |
| `password` | string | sim | mín. 12 caracteres; máx. 4096 caracteres |

Resposta **200** — OK — password changed. The link stops working and every refresh token of the user is revoked (other sessions must log in again once their access token expires).

```json
{
  "success": true,
  "data": {
    "password_reset": true
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — password that breaks the rules (same as POST /register), missing fields, invalid or already used token |
| 410 | `expired_reset_token_error` | Gone — the token expired |

[↑ índice](#índice)

### `GET /{_locale}/api/reset-password/requests/{userId}`

**List the active password reset requests of a user** · operationId `GetUserResetRequests` · 🔒 JWT

Lists the password reset requests of the user that did not expire yet. A user can list only their own requests; ROLE_ADMIN can list anyone's.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `userId` | caminho | sim | integer; mín. 1 | Id of the user |

Resposta **200** — OK — password reset requests of the user that did not expire yet (newest first)

```json
{
  "success": true,
  "data": {
    "user_id": 0,
    "active_requests": [
      {
        "id": 0,
        "created_at": "2026-01-01T00:00:00+00:00",
        "expires_at": "2026-01-01T00:00:00+00:00"
      }
    ]
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — userId is not a positive integer |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 403 | `permission_denied_error` | Forbidden — the requests belong to another user (only the user and ROLE_ADMIN can list them) |
| 404 | `user_not_found_error` | Not Found — no user with this id |

[↑ índice](#índice)

### `GET /{_locale}/api/reset-password/status/{token}`

**Check a password reset token** · operationId `CheckResetPasswordStatus` · 🔓 pública

Tells whether the token of the password reset link can still be used with POST /reset-password/confirm.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `token` | caminho | sim | string | Token of the password reset link (40 characters) |

Resposta **200** — OK — the token is valid until expires_at

```json
{
  "success": true,
  "data": {
    "valid": true,
    "expired": true,
    "used": true,
    "expires_at": "2026-01-01T00:00:00+00:00"
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `invalid_reset_token_error` | Bad Request — malformed, unknown, cancelled or already used token |
| 410 | `expired_reset_token_error` | Gone — the token expired |

[↑ índice](#índice)

### `GET /{_locale}/api/verify/email`

**Verify the email address (confirmation link)** · operationId `VerifyEmail` · 🔓 pública

Target of the link sent by POST /register and POST /resend-verification. All query parameters come from the link and are covered by its signature.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `expires` | query | sim | integer | Expiration of the link (Unix timestamp) |
| `id` | query | sim | integer; mín. 1 | Id of the user |
| `signature` | query | sim | string | Signature of the link |
| `token` | query | sim | string | Token tied to the user id and email |

Resposta **200** — OK — email verified (already_verified is true when it was verified before; opening the link again is not an error)

```json
{
  "success": true,
  "data": {
    "user_id": 0,
    "already_verified": true,
    "verified": true
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `invalid_verification_link_error` | Bad Request — invalid, expired or tampered link, a link of another account, or id that is not a positive integer |
| 404 | `user_not_found_error` | Not Found — no user with this id |

[↑ índice](#índice)

### `GET /{_locale}/api/verify/email/status/{userId}`

**Check whether an account verified its email** · operationId `GetEmailVerificationStatus` · 🔓 pública

Meant for the client to poll after POST /register (user_id comes in its answer) until the user opens the confirmation link.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `userId` | caminho | sim | integer; mín. 1 | Id of the user (user_id of POST /register) |

Resposta **200** — OK — verified tells whether the account confirmed its email

```json
{
  "success": true,
  "data": {
    "user_id": 0,
    "verified": true
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — userId is not a positive integer |
| 404 | `user_not_found_error` | Not Found — no user with this id |

[↑ índice](#índice)

### `GET /{_locale}/api/verify/email/validate`

**Check a confirmation link without verifying the email** · operationId `ValidateEmailVerificationLink` · 🔓 pública

Receives the query parameters of the confirmation link (the link of GET /verify/email) and tells whether it is still valid, without verifying the email. Call it with the same locale prefix as the link: the signature covers the whole link.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `expires` | query | sim | integer | Expiration of the link (Unix timestamp) |
| `id` | query | sim | integer; mín. 1 | Id of the user |
| `signature` | query | sim | string | Signature of the link |
| `token` | query | sim | string | Token tied to the user id and email |

Resposta **200** — OK — valid tells whether the link still works (an invalid or expired link is not an error here)

```json
{
  "success": true,
  "data": {
    "user_id": 0,
    "valid": true,
    "already_verified": true
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — id is not a positive integer |
| 404 | `user_not_found_error` | Not Found — no user with this id |

[↑ índice](#índice)

## Filmes

### `GET /{_locale}/api/movies/now-playing`

**Get now playing movies** · operationId `GetMovieNowPlaying` · 🔒 JWT

Lists the movies currently in theaters, according to TMDB.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `page` | query | não | integer; mín. 1; máx. 500; padrão `1` | Result page (1 to 500). |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — page of movies now playing in theaters

```json
{
  "success": true,
  "data": {
    "movies": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "overview": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "genre_ids": [
          0
        ],
        "adult": true,
        "video": true,
        "original_language": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "thumbnail_url": "string",
        "rating_percentage": 0,
        "release_year": 0,
        "formatted_overview": "string"
      }
    ],
    "current_page": 0,
    "total_pages": 0,
    "total_results": 0,
    "has_next": true,
    "has_previous": true,
    "next_page": 0,
    "previous_page": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid page or language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/popular`

**Get popular movies** · operationId `GetMoviePopular` · 🔒 JWT

Lists the movies currently popular on TMDB.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `page` | query | não | integer; mín. 1; máx. 500; padrão `1` | Result page (1 to 500). |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — page of popular movies

```json
{
  "success": true,
  "data": {
    "movies": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "overview": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "genre_ids": [
          0
        ],
        "adult": true,
        "video": true,
        "original_language": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "thumbnail_url": "string",
        "rating_percentage": 0,
        "release_year": 0,
        "formatted_overview": "string"
      }
    ],
    "current_page": 0,
    "total_pages": 0,
    "total_results": 0,
    "has_next": true,
    "has_previous": true,
    "next_page": 0,
    "previous_page": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid page or language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/search/{query}/{page}`

**Search movies by title** · operationId `GetMovieSearch` · 🔒 JWT

Searches TMDB movies by title. Optional filters: include_adult, language, region, year and primary_release_year.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `query` | caminho | sim | string; mín. 1 caracteres; máx. 255 caracteres | Search query (1 to 255 characters) |
| `page` | caminho | sim | integer; mín. 1; máx. 500; padrão `1` | Result page (1 to 500). |
| `include_adult` | query | não | boolean; padrão `false` | Include adult titles in the results |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |
| `region` | query | não | string; regex `^[A-Z]{2}$`; ex.: `BR` | ISO 3166-1 region used to filter the release dates (e.g. "BR") |
| `year` | query | não | integer; mín. 1874; máx. 2100 | Year of any of the release dates (1874 to 2100) |
| `primary_release_year` | query | não | integer; mín. 1874; máx. 2100 | Year of the primary release date (1874 to 2100) |

Resposta **200** — OK — page of movies matching the query

```json
{
  "success": true,
  "data": {
    "movies": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "overview": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "genre_ids": [
          0
        ],
        "adult": true,
        "video": true,
        "original_language": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "thumbnail_url": "string",
        "rating_percentage": 0,
        "release_year": 0,
        "formatted_overview": "string"
      }
    ],
    "current_page": 0,
    "total_pages": 0,
    "total_results": 0,
    "has_next": true,
    "has_previous": true,
    "next_page": 0,
    "previous_page": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — empty query or invalid filter (page, language, region, year) |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/top-rated`

**Get top rated movies** · operationId `GetMovieTopRated` · 🔒 JWT

Lists the best rated movies on TMDB.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `page` | query | não | integer; mín. 1; máx. 500; padrão `1` | Result page (1 to 500). |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — page of top rated movies

```json
{
  "success": true,
  "data": {
    "movies": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "overview": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "genre_ids": [
          0
        ],
        "adult": true,
        "video": true,
        "original_language": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "thumbnail_url": "string",
        "rating_percentage": 0,
        "release_year": 0,
        "formatted_overview": "string"
      }
    ],
    "current_page": 0,
    "total_pages": 0,
    "total_results": 0,
    "has_next": true,
    "has_previous": true,
    "next_page": 0,
    "previous_page": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid page or language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/trending/{timeWindow}`

**Get trending movies** · operationId `GetMovieTrending` · 🔒 JWT

Lists the movies trending on TMDB in the given time window (day or week).

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `timeWindow` | caminho | sim | string; um de: `day`, `week` | Time window of the trend |
| `page` | query | não | integer; mín. 1; máx. 500; padrão `1` | Result page (1 to 500). |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — page of trending movies

```json
{
  "success": true,
  "data": {
    "time_window": "string",
    "movies": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "overview": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "genre_ids": [
          0
        ],
        "adult": true,
        "video": true,
        "original_language": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "thumbnail_url": "string",
        "rating_percentage": 0,
        "release_year": 0,
        "formatted_overview": "string"
      }
    ],
    "current_page": 0,
    "total_pages": 0,
    "total_results": 0,
    "has_next": true,
    "has_previous": true,
    "next_page": 0,
    "previous_page": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid page or language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/{movieId}`

**Get detailed movie information** · operationId `GetMovieDetails` · 🔒 JWT

Retrieves the details of a movie (genres, collection, production companies, runtime...) plus derived fields: poster_url, backdrop_url, thumbnail_url, release_year, rating_percentage and formatted_runtime.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `movieId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the movie |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — details of the movie

```json
{
  "success": true,
  "data": {
    "adult": true,
    "backdrop_path": "string",
    "belongs_to_collection": {
      "id": 0,
      "name": "string",
      "poster_path": "string",
      "backdrop_path": "string"
    },
    "budget": 0,
    "genres": [
      {
        "id": 0,
        "name": "string"
      }
    ],
    "homepage": "string",
    "id": 0,
    "imdb_id": "string",
    "origin_country": [
      "string"
    ],
    "original_language": "string",
    "original_title": "string",
    "overview": "string",
    "popularity": 0.0,
    "poster_path": "string",
    "production_companies": [
      {
        "id": 0,
        "logo_path": "string",
        "name": "string",
        "origin_country": "string"
      }
    ],
    "production_countries": [
      {
        "iso_3166_1": "string",
        "name": "string"
      }
    ],
    "release_date": "string",
    "revenue": 0,
    "runtime": 0,
    "spoken_languages": [
      {
        "english_name": "string",
        "iso_639_1": "string",
        "name": "string"
      }
    ],
    "status": "string",
    "tagline": "string",
    "title": "string",
    "video": true,
    "vote_average": 0.0,
    "vote_count": 0,
    "poster_url": "string",
    "backdrop_url": "string",
    "thumbnail_url": "string",
    "release_year": 0,
    "rating_percentage": 0,
    "formatted_runtime": "string"
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — movieId out of range or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the movie does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/{movieId}/credits`

**Get movie credits (cast and crew)** · operationId `GetMovieCredits` · 🔒 JWT

Retrieves the cast and the crew of a movie.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `movieId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the movie |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — cast and crew of the movie

```json
{
  "success": true,
  "data": {
    "movie_id": 0,
    "cast": [
      {
        "adult": true,
        "gender": 0,
        "id": 0,
        "known_for_department": "string",
        "name": "string",
        "original_name": "string",
        "popularity": 0.0,
        "profile_path": "string",
        "cast_id": 0,
        "character": "string",
        "credit_id": "string",
        "order": 0
      }
    ],
    "crew": [
      {
        "adult": true,
        "gender": 0,
        "id": 0,
        "known_for_department": "string",
        "name": "string",
        "original_name": "string",
        "popularity": 0.0,
        "profile_path": "string",
        "credit_id": "string",
        "department": "string",
        "job": "string"
      }
    ]
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — movieId out of range or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the movie does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/{movieId}/images`

**Get movie images (posters, backdrops, logos)** · operationId `GetMovieImages` · 🔒 JWT

Retrieves the backdrops, posters and logos of a movie, each with ready-to-use URLs (original, w500 and w780).

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `movieId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the movie |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the images (ISO 639-1, optionally with region). When given, TMDB returns only the images tagged with that language. |

Resposta **200** — OK — backdrops, posters and logos of the movie

```json
{
  "success": true,
  "data": {
    "movie_id": 0,
    "backdrops": [
      {
        "file_path": "string",
        "width": 0,
        "height": 0,
        "aspect_ratio": 0.0,
        "vote_average": 0.0,
        "vote_count": 0,
        "iso_639_1": "string",
        "url_original": "string",
        "url_w500": "string",
        "url_w780": "string"
      }
    ],
    "posters": [
      {
        "file_path": "string",
        "width": 0,
        "height": 0,
        "aspect_ratio": 0.0,
        "vote_average": 0.0,
        "vote_count": 0,
        "iso_639_1": "string",
        "url_original": "string",
        "url_w500": "string",
        "url_w780": "string"
      }
    ],
    "logos": [
      {
        "file_path": "string",
        "width": 0,
        "height": 0,
        "aspect_ratio": 0.0,
        "vote_average": 0.0,
        "vote_count": 0,
        "iso_639_1": "string",
        "url_original": "string",
        "url_w500": "string",
        "url_w780": "string"
      }
    ]
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — movieId out of range or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the movie does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/{movieId}/recommendations`

**Get movie recommendations** · operationId `GetMovieRecommendations` · 🔒 JWT

Retrieves a page of movies that TMDB recommends from the given movie.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `movieId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the movie |
| `page` | query | não | integer; mín. 1; máx. 500; padrão `1` | Result page (1 to 500). |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — page of movies recommended from the movie

```json
{
  "success": true,
  "data": {
    "movie_id": 0,
    "movies": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "overview": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "genre_ids": [
          0
        ],
        "adult": true,
        "video": true,
        "original_language": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "thumbnail_url": "string",
        "rating_percentage": 0,
        "release_year": 0,
        "formatted_overview": "string"
      }
    ],
    "current_page": 0,
    "total_pages": 0,
    "total_results": 0,
    "has_next": true,
    "has_previous": true,
    "next_page": 0,
    "previous_page": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — movieId out of range, invalid page or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the movie does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/{movieId}/similar`

**Get similar movies** · operationId `GetMovieSimilar` · 🔒 JWT

Retrieves a page of movies similar to the given movie (TMDB matches genres and keywords).

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `movieId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the movie |
| `page` | query | não | integer; mín. 1; máx. 500; padrão `1` | Result page (1 to 500). |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — page of movies similar to the movie

```json
{
  "success": true,
  "data": {
    "movie_id": 0,
    "movies": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "overview": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "genre_ids": [
          0
        ],
        "adult": true,
        "video": true,
        "original_language": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "thumbnail_url": "string",
        "rating_percentage": 0,
        "release_year": 0,
        "formatted_overview": "string"
      }
    ],
    "current_page": 0,
    "total_pages": 0,
    "total_results": 0,
    "has_next": true,
    "has_previous": true,
    "next_page": 0,
    "previous_page": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — movieId out of range, invalid page or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the movie does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/movies/{movieId}/videos`

**Get movie videos (trailers, teasers, clips)** · operationId `GetMovieVideos` · 🔒 JWT

Retrieves the videos of a movie; trailers, teasers and clips also come in their own lists, and YouTube videos come with watch and embed URLs.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `movieId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the movie |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the videos (ISO 639-1, optionally with region). TMDB returns only the videos in that language; without it TMDB uses en-US. |

Resposta **200** — OK — videos of the movie, also split into trailers, teasers and clips

```json
{
  "success": true,
  "data": {
    "movie_id": 0,
    "videos": [
      {
        "id": "string",
        "key": "string",
        "name": "string",
        "site": "string",
        "type": "string",
        "size": 0,
        "official": true,
        "published_at": "string",
        "youtube_url": "string",
        "youtube_embed_url": "string"
      }
    ],
    "trailers": [
      {
        "id": "string",
        "key": "string",
        "name": "string",
        "site": "string",
        "type": "string",
        "size": 0,
        "official": true,
        "published_at": "string",
        "youtube_url": "string",
        "youtube_embed_url": "string"
      }
    ],
    "teasers": [
      {
        "id": "string",
        "key": "string",
        "name": "string",
        "site": "string",
        "type": "string",
        "size": 0,
        "official": true,
        "published_at": "string",
        "youtube_url": "string",
        "youtube_embed_url": "string"
      }
    ],
    "clips": [
      {
        "id": "string",
        "key": "string",
        "name": "string",
        "site": "string",
        "type": "string",
        "size": 0,
        "official": true,
        "published_at": "string",
        "youtube_url": "string",
        "youtube_embed_url": "string"
      }
    ]
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — movieId out of range or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the movie does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

## Pessoas

### `GET /{_locale}/api/person/{personId}/details`

**Get person details** · operationId `GetPersonDetails` · 🔒 JWT

Retrieves the details of a person (actor, director...) plus derived fields: profile URLs, formatted biography, age, is_alive, gender_display, birth/death years and formatted dates.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `personId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the person |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — details of the person

```json
{
  "success": true,
  "data": {
    "id": 0,
    "name": "string",
    "biography": "string",
    "birthday": "string",
    "deathday": "string",
    "place_of_birth": "string",
    "profile_path": "string",
    "known_for_department": "string",
    "popularity": 0.0,
    "gender": 0,
    "adult": true,
    "also_known_as": [
      "string"
    ],
    "homepage": "string",
    "imdb_id": "string",
    "profile_url": "string",
    "profile_large_url": "string",
    "profile_original_url": "string",
    "formatted_biography": "string",
    "age": 0,
    "is_alive": true,
    "gender_display": "string",
    "birth_year": 0,
    "death_year": 0,
    "formatted_birth_date": "string",
    "formatted_death_date": "string"
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — personId out of range or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the person does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/person/{personId}/external/ids`

**Get person external IDs** · operationId `GetPersonExternalIds` · 🔒 JWT

Retrieves the IDs of a person on other sites (IMDb, Wikidata, Facebook, Instagram, TikTok, X/Twitter, YouTube). Missing IDs come as null.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `personId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the person |

Resposta **200** — OK — external IDs of the person

```json
{
  "success": true,
  "data": {
    "person_id": 0,
    "imdb_id": "string",
    "wikidata_id": "string",
    "facebook_id": "string",
    "instagram_id": "string",
    "tiktok_id": "string",
    "twitter_id": "string",
    "youtube_id": "string",
    "freebase_mid": "string",
    "freebase_id": "string",
    "tvrage_id": 0
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — personId out of range |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the person does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/person/{personId}/images`

**Get person images** · operationId `GetPersonImages` · 🔒 JWT

Retrieves the profile pictures of a person, each with ready-to-use URLs (original, w185 and h632).

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `personId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the person |

Resposta **200** — OK — profile pictures of the person

```json
{
  "success": true,
  "data": {
    "person_id": 0,
    "profiles": [
      {
        "file_path": "string",
        "width": 0,
        "height": 0,
        "aspect_ratio": 0.0,
        "vote_average": 0.0,
        "vote_count": 0,
        "iso_639_1": "string",
        "url_original": "string",
        "url_w185": "string",
        "url_h632": "string"
      }
    ]
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — personId out of range |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the person does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/person/{personId}/movie/credits`

**Get person movie credits** · operationId `GetPersonMovieCredits` · 🔒 JWT

Retrieves the movies a person acted in (cast) and worked on (crew).

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `personId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the person |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — movie credits of the person

```json
{
  "success": true,
  "data": {
    "person_id": 0,
    "cast": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "character": "string",
        "credit_id": "string",
        "order": 0,
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "adult": true,
        "genre_ids": [
          0
        ],
        "original_language": "string",
        "overview": "string",
        "video": true,
        "poster_url": "string",
        "backdrop_url": "string",
        "release_year": 0,
        "rating_percentage": 0
      }
    ],
    "crew": [
      {
        "id": 0,
        "title": "string",
        "original_title": "string",
        "job": "string",
        "department": "string",
        "credit_id": "string",
        "release_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "adult": true,
        "genre_ids": [
          0
        ],
        "original_language": "string",
        "overview": "string",
        "video": true,
        "poster_url": "string",
        "backdrop_url": "string",
        "release_year": 0,
        "rating_percentage": 0
      }
    ]
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — personId out of range or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the person does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/person/{personId}/tv/credits`

**Get person TV credits** · operationId `GetPersonTvCredits` · 🔒 JWT

Retrieves the TV shows a person acted in (cast) and worked on (crew).

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `personId` | caminho | sim | integer; mín. 1; máx. 999999999 | TMDB ID of the person |
| `language` | query | não | string; regex `^[a-z]{2}(-[A-Z]{2})?$`; ex.: `pt-BR` | Language of the TMDB content (ISO 639-1, optionally with an ISO 3166-1 region: "pt", "pt-BR", "en-US"). Without it TMDB answers in English. |

Resposta **200** — OK — TV credits of the person

```json
{
  "success": true,
  "data": {
    "person_id": 0,
    "cast": [
      {
        "id": 0,
        "name": "string",
        "original_name": "string",
        "character": "string",
        "credit_id": "string",
        "episode_count": 0,
        "first_air_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "adult": true,
        "genre_ids": [
          0
        ],
        "origin_country": [
          "string"
        ],
        "original_language": "string",
        "overview": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "first_air_year": 0,
        "rating_percentage": 0
      }
    ],
    "crew": [
      {
        "id": 0,
        "name": "string",
        "original_name": "string",
        "job": "string",
        "department": "string",
        "credit_id": "string",
        "episode_count": 0,
        "first_air_date": "string",
        "poster_path": "string",
        "backdrop_path": "string",
        "vote_average": 0.0,
        "vote_count": 0,
        "popularity": 0.0,
        "adult": true,
        "genre_ids": [
          0
        ],
        "origin_country": [
          "string"
        ],
        "original_language": "string",
        "overview": "string",
        "poster_url": "string",
        "backdrop_url": "string",
        "first_air_year": 0,
        "rating_percentage": 0
      }
    ]
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — personId out of range or malformed language |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the person does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with an invalid body |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

## Imagens

### `GET /{_locale}/api/image/{endpoint}`

**Get a TMDB image in its original size** · operationId `GetOriginalImage` · 🔒 JWT

Same as GET /image/{size}/{endpoint} with size "original", but the default format is binary.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `endpoint` | caminho | sim | string; regex `^[a-zA-Z0-9_.-]+\.(jpg\|jpeg\|png\|webp\|gif)$` | TMDB file name, as in poster_path/backdrop_path/file_path without the leading slash (e.g. "kqjL17yufvn9OVLyXYpvtyrFfak.jpg") |
| `format` | query | não | string; padrão `"binary"`; um de: `binary`, `base64`, `url` | Response format |
| `quality` | query | não | integer; mín. 1; máx. 100 | JPEG quality used to re-encode the image (only JPEG images; without it the image is returned as is) |
| `cache` | query | não | boolean; padrão `true` | format=binary only: false sends Cache-Control: no-cache instead of public, max-age=86400 |

Resposta **200** — OK — with format=binary (default) the image itself (Content-Type image/jpeg, image/png, image/webp or image/gif); with format=base64 the JSON below

```json
{
  "success": true,
  "data": {
    "endpoint": "string",
    "size": "string",
    "format": "string",
    "mime_type": "string",
    "content_length": 0,
    "url": "string",
    "base64": "string"
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 302 |  | Found — with format=url, redirect (Location header) to the image on the TMDB CDN |
| 400 | `user_validation_error` | Bad Request — invalid endpoint, format or quality |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the image does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with content that is not an image |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/image/{size}/{endpoint}`

**Get a TMDB image in a given size** · operationId `GetImage` · 🔒 JWT

Fetches an image from the TMDB CDN. format=base64 (default) returns JSON with a data URI, format=binary returns the image bytes and format=url redirects to the CDN. quality (1-100) re-encodes JPEG images.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `size` | caminho | sim | string; um de: `w45`, `w92`, `w154`, `w185`, `w300`, `w342`, `w500`, `w780`, `w1280`, `h632`, `original` | TMDB image size (see GET /images/sizes for the sizes of each image type) |
| `endpoint` | caminho | sim | string; regex `^[a-zA-Z0-9_.-]+\.(jpg\|jpeg\|png\|webp\|gif)$` | TMDB file name, as in poster_path/backdrop_path/file_path without the leading slash (e.g. "kqjL17yufvn9OVLyXYpvtyrFfak.jpg") |
| `format` | query | não | string; padrão `"base64"`; um de: `binary`, `base64`, `url` | Response format |
| `quality` | query | não | integer; mín. 1; máx. 100 | JPEG quality used to re-encode the image (only JPEG images; without it the image is returned as is) |
| `cache` | query | não | boolean; padrão `true` | format=binary only: false sends Cache-Control: no-cache instead of public, max-age=86400 |

Resposta **200** — OK — with format=base64 (default) the JSON below; with format=binary the image itself (Content-Type image/jpeg, image/png, image/webp or image/gif)

```json
{
  "success": true,
  "data": {
    "endpoint": "string",
    "size": "string",
    "format": "string",
    "mime_type": "string",
    "content_length": 0,
    "url": "string",
    "base64": "string"
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 302 |  | Found — with format=url, redirect (Location header) to the image on the TMDB CDN |
| 400 | `user_validation_error` | Bad Request — invalid endpoint, format or quality |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |
| 404 | `business_logic_error` | Not Found — the image does not exist on TMDB |
| 502 | `external_service_error` | Bad Gateway — TMDB answered with an error or with content that is not an image |
| 503 | `external_service_error` | Service Unavailable — TMDB unreachable or its rate limit was reached |

[↑ índice](#índice)

### `GET /{_locale}/api/images/info/{endpoint}`

**Get image information** · operationId `GetImageInfo` · 🔒 JWT

Returns the TMDB CDN URL and the file extension of an image for the given size, without downloading it.

| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |
|---|---|---|---|---|
| `endpoint` | caminho | sim | string; regex `^[a-zA-Z0-9_.-]+\.(jpg\|jpeg\|png\|webp\|gif)$` | TMDB file name, as in poster_path/backdrop_path/file_path without the leading slash (e.g. "kqjL17yufvn9OVLyXYpvtyrFfak.jpg") |
| `size` | query | não | string; padrão `"original"`; um de: `w45`, `w92`, `w154`, `w185`, `w300`, `w342`, `w500`, `w780`, `w1280`, `h632`, `original` | TMDB image size |

Resposta **200** — OK — URL and file extension of the image (TMDB is not queried)

```json
{
  "success": true,
  "data": {
    "endpoint": "string",
    "size": "string",
    "url": "string",
    "file_extension": "string"
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 400 | `user_validation_error` | Bad Request — invalid endpoint or size |
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |

[↑ índice](#índice)

### `GET /{_locale}/api/images/sizes`

**List supported image sizes and formats** · operationId `GetImageSizes` · 🔒 JWT

Lists the TMDB image sizes per image type, the response formats and the JPEG quality limits accepted by the image routes, with usage examples for the current locale.

Resposta **200** — OK — supported sizes, formats, quality limits and usage examples

```json
{
  "success": true,
  "data": {
    "supported_sizes": {},
    "supported_formats": [
      "string"
    ],
    "cache_enabled": true,
    "quality_options": {},
    "usage_examples": {}
  },
  "message": "string"
}
```

Outras respostas:

| Status | `type` | Quando |
|---|---|---|
| 401 | (formato do Lexik) | Unauthorized — JWT missing, invalid or expired |

[↑ índice](#índice)

## Renovação do token (fora do Swagger)

### `POST /{_locale}/api/token/refresh`

**Troca o refresh token por um JWT novo** · 🔓 pública (quem chama está com o JWT vencido)

Atendida pelo GesdinetJWTRefreshTokenBundle (sem controller da aplicação), por isso não aparece no Swagger.

Corpo (JSON):

| Campo | Tipo | Obrigatório | Regras |
|---|---|---|---|
| `refresh_token` | string | sim | o `refresh_token` recebido no login |

Resposta **200**:

```json
{
  "token": "string",
  "refresh_token": "string"
}
```

| Erro | Formato | Quando |
|---|---|---|
| 401 | `{"code": 401, "message": "..."}` | refresh token inexistente, vencido ou revogado (a troca de senha revoga todos os do usuário) |

[↑ índice](#índice)
