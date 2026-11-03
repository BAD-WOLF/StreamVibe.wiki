O que mudou no projeto, do mais recente para o mais antigo, com foco no que afeta quem **usa** a API (o front, outros clientes) e quem **trabalha** no código.

> [!IMPORTANT]
> 🔀 **Gitflow:** esta página é atualizada **no branch de release** (`git flow release start x.y.z`), junto com o número da versão: é um dos poucos ajustes que um release aceita. Hotfix também deixa sua linha aqui. Mudança de contrato da API sempre aparece, com o "antes" e o "agora".

## nov/2026 — wiki reescrita

- A wiki passou a ser a documentação completa do projeto, para quem nunca o viu:
  - a trilha [Comece Aqui](Comece-Aqui);
  - a [Filosofia do Projeto](Filosofia-do-Projeto) e as páginas de código, de funcionalidade e de referência;
  - as [Receitas](Receitas) e a [Solução de Problemas](Solução-de-Problemas).
- O **Gitflow** virou o eixo do trabalho em toda a wiki ([Git e Contribuição](Git-e-Contribuição)), com lembretes nos pontos de risco.
- O **mapa da infraestrutura** da Home foi redesenhado com o estado atual e passou a ser gerado de um texto versionado (`ferramentas/gerar_mapa.py`; veja [Mapa da Infraestrutura](Mapa-da-Infraestrutura)).
- A [Referência da API](Referência-da-API) passou a ser gerada do OpenAPI (`ferramentas/gerar_referencia_api.py`).
- As páginas antigas (guia de setup, guia do front com Symfony UX e instalação do Symfony CLI) viraram ponteiros para as novas.
- A página [Frontend](Frontend) passou a mostrar o front ligado a todas as rotas da API e o que ainda depende do backend. O detalhe do front está na [wiki do front](https://github.com/BAD-WOLF/react-front-streamvibe/wiki).

## out/2026 — revisão geral do backend

Uma revisão de ponta a ponta: segurança, erros 500, o auto-mapping funcionando de verdade, o contrato honesto, testes de API e um ambiente de teste isolado. O código guarda o porquê de cada mudança nas `NOTA (out/2026)`.

### Para quem consome a API

**Regras gerais:**
- toda resposta de sucesso passou a ser `{"success": true, "data": {...}, "message": "..."}`, com `data` igual ao que o Swagger documenta;
- saíram `errors: []` e `error` das respostas de sucesso; o formato dos erros não mudou;
- datas em ISO 8601 (`2026-10-28T15:04:05+00:00`), não mais `Y-m-d H:i:s`;
- erros com o status certo (400, 401, 403, 404, 409, 410, 422, 429, 502, 503), e não mais 500 para quase tudo.

**Rotas:**
- a verificação de email entrou no prefixo de idioma: `/api/verify/email…` passou a `/{_locale}/api/verify/email…`. Links enviados antes da mudança deixaram de funcionar (valem 1 hora; basta pedir outro);
- saiu o `POST /api/verify/email/resend`: o reenvio é só o `POST /{_locale}/api/resend-verification`;
- o prefixo de idioma passou a aceitar só `en`, `pt_BR` e `es` (outro valor dá 404);
- rotas novas:
  - `POST /reset-password/confirm` (antes não havia como definir a senha nova);
  - `GET /person/{personId}/tv/credits`;
  - `GET /person/{personId}/images`;
  - `GET /person/{personId}/external/ids`;
  - `GET /health`.

**Autenticação:**

| Endpoint | Antes | Agora |
|---|---|---|
| `POST /register` | sem envelope: `message`, `userId`, `emailSent`, `wasEmailSent` e `verificationUrl` (o link assinado!) | `data.user_id`; o link só vai por email |
| `POST /resend-verification` | `data.email_sent` + `error` + `errors` | `data.email_sent` |
| `POST /reset-password` | sem envelope: `request_id`, `user_id`, `expires_at`, `email_sent`, `expiry_status` | `data: {email_sent, expires_at}` |
| `GET /reset-password/status/{token}` | sem envelope, com `is_token_active` (igual a `valid`) | `data: {valid, expired, used, expires_at}` |
| `POST /reset-password/cancel` | sem envelope: `cancelled`, `token` (devolvia o token) e `cancelled_at` | `data: {cancelled}` |
| `GET /reset-password/requests/{userId}` | qualquer usuário via os pedidos de outro; `active_requests` era a contagem | só o dono ou `ROLE_ADMIN`; `data.active_requests` é a lista `[{id, created_at, expires_at}]` |
| `GET /verify/email/status/{userId}` | devolvia o **email** de qualquer id (público) | `data: {user_id, verified}` |

**Filmes, pessoas e imagens:**

| Endpoint | Mudança |
|---|---|
| listas (`search`, `trending`, `popular`, `top-rated`, `now-playing`) | saiu `errors`; o trending ganhou `time_window`. `language` passou a chegar ao TMDB, e a busca passou a usar `region`, `year` e `primary_release_year` |
| `GET /movies/{movieId}` | antes sem envelope; agora em `data`. Saiu `genre_names` (repetia `genres[].name`); entraram `poster_url`, `backdrop_url`, `thumbnail_url`, `budget`, `revenue`, `original_language` e `video` |
| `GET /movies/{movieId}/credits` | antes sem envelope; agora `data: {movie_id, cast, crew}`. Saíram `directors`, `cast_count`, `crew_count` e `has_director` (o cliente tira tudo de `cast` e `crew`) |
| `GET /movies/{movieId}/images` | saiu `data.images`, cópia de `backdrops`, `posters` e `logos` |
| similares e recomendações | antes a mesma lista duas vezes (`results` e `similar`/`recommendations`) e a paginação aninhada; agora `data.movies` com a paginação achatada, como nas outras listas, e o mesmo item de filme. Ganharam `?page=` |
| `GET /movies/{movieId}/videos` | saiu `data.results` (era o `videos` repetido); `trailers`, `teasers` e `clips` continuam |
| `GET /person/{personId}/details` | `data.person.*` passou a `data.*` |
| `GET /person/{personId}/movie/credits` | saiu `total_credits`; entrou `person_id` |
| `GET /image/{size}/{endpoint}?format=base64` | antes sem envelope; agora `data: {endpoint, size, format, mime_type, content_length, url, base64}`. O `size` passou a ser o tamanho do TMDB (`w500`); os bytes estão em `content_length` |
| `GET /images/info/{endpoint}` | só o que a informação sabe: `data: {endpoint, size, url, file_extension}` (antes, quase tudo `null`) |
| `GET /images/sizes` | `usage_examples` com o idioma (os antigos davam 404); saiu `quality_options.default`, que nunca era aplicado. `w45` e `w300` passaram a funcionar nas rotas de imagem |
| `{endpoint}` das rotas de imagem | não aceita mais barra |

### Segurança

- rotas com prefixo de idioma inventado (`/xyz/api/…`, `/pt-BR/api/…`) escapavam do firewall e respondiam **sem token**; fechado;
- o cadastro e o reenvio devolviam o **link assinado de verificação** na resposta, o que permitia confirmar o email de outra pessoa; o link agora só vai por email;
- o status de verificação, que é público, devolvia o email de qualquer id; não devolve mais;
- a lista de pedidos de troca de senha de um usuário ficou restrita ao dono e ao `ROLE_ADMIN`;
- o `/test/mapping`, que era público em produção, passou a existir só em dev;
- as chaves JWT e a chave do cofre de produção saíram das imagens Docker (o `SYMFONY_DECRYPTION_SECRET` abre o cofre em produção).

### Para quem trabalha no código

- **Clean Architecture de fato:**
  - portas na Application (TMDB, imagem, verificação de email, troca de senha, refresh tokens) e adaptadores na Infrastructure;
  - mapeamento do Doctrine em XML, fora do Domain;
  - os casos de uso deixaram de conhecer o HttpClient.
- **Espelhamento completo:**
  - uma EntryPoint, um Controller, um UseCase, um par de DTOs e um Output por endpoint;
  - as pastas `Auth` e `Movies` viraram `Authentication` e `Movie`;
  - os controllers perderam os `#[Route]` extras e os `try/catch`.
- **Auto-mapping de verdade:** o setter do trait ganhou `#[Required]`, e o fallback `toArray()` saiu. Veja [Auto-Mapping](Auto-Mapping).
- **Entrada tipada:**
  - `JsonBody` para todo corpo JSON;
  - `RouteRequirement::INTEGER` para ids (antes, um id gigante dava 500);
  - constraints reaproveitáveis (`NewPassword`, `LanguageCode`, `ImageEndpoint`).
- **Testes:**
  - testes de API para todas as rotas, o `OpenApiContractTest` e o `ApiAccessControlTest`: 311 testes;
  - chaves JWT só de teste;
  - `MAILER_DSN=null://null` forçado;
  - o CI passou a rodar o PHPUnit, uma suíte por passo.
- **Docker:**
  - stack de teste isolado (`compose.test.yaml`, banco em memória), que sobe junto com o dev;
  - imagem de produção em PHP-FPM sem dependências de dev;
  - o entrypoint passou a gerar as chaves JWT se faltarem;
  - as imagens de dev e de teste deixaram de rodar `composer update` no build;
  - o Dependabot cuida das atualizações.

## Linha do tempo anterior

Do histórico do Git do backend (até out/2025) e das `NOTA`s no código (2026):

| Quando | O quê |
|---|---|
| fev–abr/2025 | começo do projeto em Symfony com telas Twig; busca de filmes no TMDB; troca de senha com email; Docker para o Symfony; Sentry |
| abr–mai/2025 | configuração do Platform.sh; front em React montado pelo Symfony UX |
| jun/2025 | **as telas Twig saem**: a aplicação vira API (DTOs, JSON); JWT com o LexikJWTAuthenticationBundle e refresh token; os primeiros recursos do API Platform e a documentação; front React reorganizado |
| jul/2025 | troca de senha como API REST; detalhes de pessoa; estrutura de controllers unificada; login e cadastro no front |
| ago/2025 | rotas com prefixo de idioma; internacionalização com os patches do tradutor (chave separada por espaço); documentação da API pública e "tighten API security" (o `access_control` que exige JWT) |
| set/2025 | o front vira **repositório próprio** (submódulo `assets/react`), com Docker próprio; Dev Containers |
| out/2025 | link da wiki no README |
| ago/2026 | ajustes no mapeamento DTO → Output (a base do auto-mapping); créditos e imagens saem dos detalhes de pessoa; a migration atual do banco |
| out/2026 | a revisão geral acima |
