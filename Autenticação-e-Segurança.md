Como a API sabe quem está chamando, quais rotas são abertas e quais regras de segurança o projeto segue.

## Visão rápida

```mermaid
sequenceDiagram
    participant C as Cliente
    participant API as API
    C->>API: POST /api/login_check {email, password}
    API-->>C: 200 {token (JWT, 1 h), refresh_token (30 dias)}
    C->>API: GET /pt_BR/api/movies/popular (Authorization: Bearer token)
    API-->>C: 200 {...}
    Note over C,API: o JWT venceu
    C->>API: GET ... (token vencido)
    API-->>C: 401 {"code":401,"message":"Expired JWT Token"}
    C->>API: POST /pt_BR/api/token/refresh {refresh_token}
    API-->>C: 200 {token novo, refresh_token}
```

## Login

`POST /api/login_check`, **sem** prefixo de idioma. Corpo: `{"email": "...", "password": "..."}`.

- Quem atende é o próprio Symfony (firewall `login`, `json_login`) com o LexikJWTAuthenticationBundle. Não há controller nosso.
- Resposta: `{"token": "<JWT>", "refresh_token": "<string>"}`.
- O **JWT** vale **1 hora** (padrão do Lexik) e é assinado com RS256 pelo par de chaves em `config/jwt/` (veja [Configuração e Segredos](Configuração-e-Segredos)).
- O **refresh token** vale **30 dias** (padrão do Gesdinet) e fica gravado na tabela `refresh_tokens`.

**Conta não verificada não entra.** O `UserCheckerAuthLogin` (`src/Infrastructure/Security/UserCheckerAuthLogin.php`) recusa com **401** e a mensagem "Almost there! Check your email to activate your account!!". Senha ou email errados dão **401** "Invalid credentials.".

## Usando o token

Envie em toda rota protegida:

```
Authorization: Bearer <JWT>
```

| Problema com o token | Resposta |
|---|---|
| não veio | 401 `{"code":401,"message":"JWT Token not found"}` |
| venceu | 401 `"Expired JWT Token"` |
| assinatura ou formato inválido | 401 `"Invalid JWT Token"` |

No Swagger: botão **Authorize** → `Bearer <JWT>`. A autorização fica salva entre recargas (`persistAuthorization`).

## Renovação

`POST /{_locale}/api/token/refresh` com `{"refresh_token": "..."}` devolve um JWT novo. A rota é **pública**, porque quem chama está justamente com o JWT vencido. É atendida pelo GesdinetJWTRefreshTokenBundle (`refresh_jwt` no firewall `api`, `check_path` pelo nome da rota, o que funciona em qualquer idioma).

**A troca de senha revoga todos os refresh tokens do usuário** (`RefreshTokenRevoker`). Depois de trocar a senha, todas as sessões precisam de login de novo assim que o JWT atual vencer.

## Rotas públicas e protegidas

A regra é **"tudo protegido, exceto o que está liberado"** (`config/packages/security.yaml`, `access_control`, avaliado de cima para baixo):

| Caminho | Acesso | Por quê |
|---|---|---|
| `/{locale}/api/register`, `/verify/...`, `/resend-verification`, `/doc...` | 🔓 público | quem se cadastra ou confirma o email ainda não consegue logar; a documentação é aberta |
| `/{locale}/api/reset-password`, `/reset-password/status/{token}`, `/reset-password/cancel`, `/reset-password/confirm` | 🔓 público | quem está trocando a senha não está logado |
| `/{locale}/api/token/refresh` | 🔓 público | o JWT de quem chama já venceu |
| `/api/login_check` | 🔓 público | é o login |
| `/{locale}/api/reset-password/requests/{userId}` | 🔒 JWT + dono ou `ROLE_ADMIN` | lista os pedidos de troca de senha de um usuário |
| todo o resto de `/{locale}/api/...` (filmes, pessoas, imagens) | 🔒 JWT | |
| `/health` | 🔓 público | health check (fora da API) |

O teste `tests/Application/Api/Security/ApiAccessControlTest.php` confere essa tabela rota a rota. Mudou uma regra? Mude o teste junto.

> [!IMPORTANT]
> 🔀 **Gitflow:** regra de acesso muda num branch `feature/`, com o `ApiAccessControlTest` ajustado no mesmo commit, e passa pela revisão do pull request. **Brecha de segurança em produção** é sempre `hotfix/` (`git flow hotfix start …`): ela não pode esperar o próximo release.

### O idioma do caminho é restrito, e isso é uma regra de segurança

O firewall `api` e as regras usam o padrão `^/[a-z]{2}(_[A-Z]{2})?/api`. As rotas aceitam só `en`, `pt_BR` e `es` (`requirements` em `config/routes/api_platform.yaml`, `api_doc.yaml` e `gesdinet_jwt_refresh_token.yaml`).

Até outubro de 2026 o `{_locale}` das rotas aceitava **qualquer** valor. Com isso, `/xyz/api/movies/popular` ou `/pt-BR/api/...` casavam com a rota, mas **não** com o firewall, e eram atendidas **sem token**. **Nunca afrouxe esse requisito** sem ajustar o firewall junto. O `ApiAccessControlTest` cobre os casos.

## Dono ou administrador

Rotas que mostram dados de um usuário específico conferem no **caso de uso** se quem chama é o dono:

```php
if (!$request->requesterIsAdmin && $request->requesterId !== $request->userId) {
    throw PermissionDeniedException::notOwner('password reset requests', $request->userId, $request->requesterId);
}
```

- O controller recebe o usuário logado com `#[CurrentUser] User $requester` e passa `requesterId` e `requesterIsAdmin` (`$this->isGranted("ROLE_ADMIN")`) no Request DTO.
- Outro usuário recebe **403** `permission_denied_error`.
- Exemplo completo: `GetUserPasswordResetRequestsUseCase`.

## Papéis

| Papel | Quem tem | O que libera hoje |
|---|---|---|
| `ROLE_USER` | toda conta | todas as rotas 🔒 |
| `ROLE_ADMIN` | atribuído manualmente (coluna `roles` da tabela `user`) | ver dados de outros usuários (`requests/{userId}`) |

Para dar `ROLE_ADMIN` em dev:

```bash
docker compose exec app php bin/console dbal:run-sql "UPDATE \"user\" SET roles = '[\"ROLE_ADMIN\"]' WHERE email = 'dev@example.com'"
```

Depois, faça o login de novo: os papéis vão dentro do JWT.

## Senhas

- Hash `auto` do Symfony (bcrypt ou argon2, o melhor disponível). Nos testes o custo é mínimo, para ficar rápido.
- Regras de senha nova (cadastro e troca), pela constraint `NewPassword`:
  - 12 a 4096 caracteres;
  - força média;
  - não pode constar no haveibeenpwned.

## CORS

O NelmioCorsBundle (`config/packages/nelmio_cors.yaml`) libera as origens que casam com a regex `CORS_ALLOW_ORIGIN`: no `.env`, `localhost`, `127.0.0.1` e o domínio do front, em qualquer porta. São liberados os métodos `GET`, `POST`, `PUT`, `PATCH`, `DELETE` e `OPTIONS`, e os cabeçalhos `Content-Type` e `Authorization`. Nos testes, `*`.

## Segredos

Chaves JWT, cofre de produção e `.env.*.local` **nunca** vão para o git nem para imagens Docker (`.gitignore` e `.dockerignore`). Veja [Configuração e Segredos](Configuração-e-Segredos).

## Checklist de segurança para rota nova

- [ ] A rota precisa mesmo ser pública? Se sim, a regex do `access_control` foi ajustada **e** o `ApiAccessControlTest` também.
- [ ] Se mostra dados de um usuário, o caso de uso confere dono ou `ROLE_ADMIN`?
- [ ] A resposta não vaza dados de outras pessoas (email de terceiros, ids internos, tokens, links assinados)?
- [ ] Erros não expõem detalhes internos? O `ExceptionListener` cuida disso se a exceção for de domínio.
- [ ] Os requisitos de rota usam `RouteRequirement`, e não `\d+`?
