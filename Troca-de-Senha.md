Como alguém que esqueceu a senha define uma nova, com um link enviado por email.

## O fluxo

```mermaid
sequenceDiagram
    participant U as Pessoa
    participant F as Frontend
    participant API as API
    participant M as Email
    U->>F: "esqueci a senha" + email
    F->>API: POST /{locale}/api/reset-password {email}
    API->>M: email com link para o front (vale 1 h)
    API-->>F: 200 {data: {email_sent: true, expires_at}}
    U->>M: clica no link
    M->>F: {FRONTEND_UI_DOMAIN}/auth/repassword/{token}
    F->>API: GET /{locale}/api/reset-password/status/{token}
    API-->>F: 200 {data: {valid: true, expires_at, ...}} ou 400/410
    U->>F: digita a senha nova
    F->>API: POST /{locale}/api/reset-password/confirm {token, password}
    API->>API: troca a senha, invalida o token e revoga os refresh tokens
    API-->>F: 200 {data: {password_reset: true}}
```

O link do email aponta para o **frontend** (template `templates/reset_password/email.html.twig`):

```twig
<a href="{{ FRONTEND_UI_DOMAIN ~ '/auth/repassword/' ~ resetToken.token }}">
```

O front tem a rota `/:_locale?/auth/repassword/:token?`. `FRONTEND_UI_DOMAIN` vem do ambiente; veja [Configuração e Segredos](Configuração-e-Segredos).

## Os endpoints

| Endpoint | Acesso | Para quê |
|---|---|---|
| `POST /{locale}/api/reset-password` | 🔓 | pede o link |
| `GET /{locale}/api/reset-password/status/{token}` | 🔓 | o token ainda vale? |
| `POST /{locale}/api/reset-password/confirm` | 🔓 | define a senha nova (`{token, password}`) |
| `POST /{locale}/api/reset-password/cancel` | 🔓 | cancela o pedido, para o "não fui eu" (`{token}`) |
| `GET /{locale}/api/reset-password/requests/{userId}` | 🔒 dono ou `ROLE_ADMIN` | lista os pedidos ainda válidos de um usuário |

Detalhes de entrada e saída na [Referência da API](Referência-da-API).

## Regras

**Pedir o link** (`POST /reset-password`):

| Situação | Resposta |
|---|---|
| conta verificada, sem pedido ativo | **200** `{email_sent: true, expires_at}` e email enviado |
| já existe um pedido válido | **200** `{email_sent: false, expires_at}`: não manda outro email, informa até quando o atual vale |
| email sem conta | **200** `{email_sent: false}`, sem `expires_at`, com mensagem genérica |
| conta **não verificada** | **403** `user_not_verified_error` com `action_required: email_verification` |
| dois pedidos quase ao mesmo tempo, os dois sem ver o pedido do outro | **429** `rate_limit_exceeded_error` com `Retry-After`. É a rede de segurança do limite do bundle: em pedidos em sequência, o segundo cai na linha "já existe um pedido válido" |
| o email não pôde ser enviado | **503** `email_delivery_error`. O token criado é apagado, para não sobrar pedido órfão |

**Conferir o token** (`GET /status/{token}`):
- **200**, com `valid: true`, `expired: false`, `used: false` e `expires_at`;
- **400** `invalid_reset_token_error` para token malformado, desconhecido, cancelado ou já usado;
- **410** `expired_reset_token_error` para token vencido, com `action_required: request_new_token`.

**Confirmar** (`POST /confirm`):
- o token passa pelas mesmas regras de 400 e 410;
- a senha passa pela mesma regra do cadastro (`NewPassword`);
- **senha fraca dá 400 e o token continua valendo**, para a pessoa tentar de novo;
- no sucesso, o token é invalidado (não serve uma segunda vez) e **todos os refresh tokens** do usuário são revogados.

**Cancelar** (`POST /cancel`):
- **200** `{cancelled: true}`;
- token inexistente, vencido ou já usado dá **404** `reset_token_not_found_error`.

**Listar pedidos** (`GET /requests/{userId}`):
- **200** `{user_id, active_requests: [{id, created_at, expires_at}]}`;
- outro usuário recebe **403**; usuário inexistente, **404**.

## Configuração

- **Validade do link e intervalo mínimo entre pedidos:** os padrões do SymfonyCasts ResetPasswordBundle, 1 hora cada (`config/packages/reset_password.yaml`).
- **Tabela:** os pedidos ficam em `reset_password_solicitation` (entidade `ResetPasswordSolicitation`).
- **Limpeza automática:** `enable_garbage_collection: false`. Pedidos vencidos de um usuário são removidos quando ele faz um pedido novo.

> [!IMPORTANT]
> 🔀 **Gitflow:** mudar a validade do link ou o intervalo entre pedidos é mudar a configuração do bundle: branch `feature/`, e os testes de `ResetPasswordApiTest` rodando antes do pull request.

## Onde está o código

| Peça | Arquivo |
|---|---|
| casos de uso | `src/Application/Authentication/UseCase/ResetPassword/{Solicitation,CheckStatus,Confirm,Cancel,UserRequests}/*UseCase.php` |
| portas | `src/Application/Authentication/Port/PasswordResetInterface.php` e `RefreshTokenRevokerInterface.php` |
| adaptadores | `src/Infrastructure/Security/PasswordResetManager.php` (gera, valida e remove tokens; envia o email) e `RefreshTokenRevoker.php` |
| repositório | `src/Infrastructure/Persistence/Repository/ResetPasswordSolicitationRepository.php` |
| testes | `tests/Application/Api/Authentication/ResetPasswordApiTest.php` e os unitários em `tests/Unit/Application/Authentication/UseCase/ResetPassword/` |

> [!NOTE]
> O front usa as quatro rotas deste fluxo (nov/2026). O link do email cai em `/{locale}/auth/repassword/{token}`, que confere o token pelo `status` e mostra o formulário da senha nova, o "não pedi isso" (`cancel`) e os avisos de link inválido ou vencido. Veja [Frontend](Frontend).
