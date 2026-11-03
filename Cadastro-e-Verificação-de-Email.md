Como uma conta nasce e por que ela só consegue logar depois de confirmar o email.

## O fluxo

```mermaid
sequenceDiagram
    participant U as Pessoa
    participant F as Frontend
    participant API as API
    participant M as Email
    U->>F: preenche email, senha e aceita os termos
    F->>API: POST /{locale}/api/register {email, password, agreeTerms: true}
    API->>API: cria a conta com is_verified = false
    API->>M: email com link assinado (vale 1 h)
    API-->>F: 201 {data: {user_id}}
    U->>M: abre o email e clica no link
    M->>API: GET /{locale}/api/verify/email?expires=...&id=...&signature=...&token=...
    API->>API: confere a assinatura e marca is_verified = true
    API-->>U: 200 {data: {user_id, already_verified: false, verified: true}}
    U->>F: faz login
    F->>API: POST /api/login_check
    API-->>F: 200 {token, refresh_token}
```

## Os endpoints

Todos são públicos. Entradas, saídas e erros completos estão na [Referência da API](Referência-da-API).

| Endpoint | Para quê |
|---|---|
| `POST /{locale}/api/register` | cria a conta e manda o email de confirmação |
| `GET /{locale}/api/verify/email?expires&id&signature&token` | é o link do email: confirma a conta |
| `GET /{locale}/api/verify/email/validate?expires&id&signature&token` | confere o link **sem** confirmar (para o front decidir o que mostrar) |
| `GET /{locale}/api/verify/email/status/{userId}` | diz se uma conta já confirmou (`{user_id, verified}`) |
| `POST /{locale}/api/resend-verification` | manda um email de confirmação novo |

## Regras do cadastro

| Situação | Resposta |
|---|---|
| email novo e dados válidos | **201**: conta criada (não verificada) e email enviado |
| email de conta **não verificada** | **201** com a mesma resposta: só reenvia o email, sem criar segunda conta |
| email de conta **já verificada** | **409** `user_already_exists_error` |
| dois cadastros iguais ao mesmo tempo | um vence; o outro recebe **409** (o índice único do banco segura) |
| dados inválidos (email, senha fraca, `agreeTerms` diferente de `true`, corpo que não é JSON, tipo errado) | **400** `user_validation_error` com a lista de campos |
| o email não pôde ser enviado | **503** `email_delivery_error`. A conta **fica criada**; peça outro email com `POST /resend-verification` |

**Senha:** 12 a 4096 caracteres, força média e não pode estar em vazamentos conhecidos (veja [Validação](Validação)). **`agreeTerms`** precisa ir como `true`.

## O link de confirmação

- É uma URL **assinada** pelo VerifyEmailBundle (`EmailVerifier::sendConfirmationEmail()`), para a rota `GET /{locale}/api/verify/email`.
- Usa o idioma da requisição que pediu o email.
- Vale **1 hora** (padrão do bundle).
- A assinatura cobre a URL inteira, inclusive o idioma do caminho. Trocar `pt_BR` por `en` no link **invalida** o link.
- Respostas:
  - **400** `invalid_verification_link_error` para link adulterado, vencido ou de outra conta;
  - **404** se o usuário não existe mais;
  - **200** com `already_verified: true` se a conta já estava confirmada.

> [!NOTE]
> O link aponta para a **API**, então quem clica vê o JSON de resposta. A página do front que faz isso direito já existe (`/{locale}/auth/verify-email`): ela chama `/verify/email/validate` e, com o clique, `/verify/email`. Falta o link do email apontar para ela; a pendência está em [Decisões e Pendências](Decisões-e-Pendências).

## Reenvio

`POST /{locale}/api/resend-verification` com `{"email": "..."}`:

| Situação | Resposta |
|---|---|
| conta não verificada | **200** `{email_sent: true}`, com email novo |
| email sem conta | **200** `{email_sent: false}` e mensagem genérica |
| conta já verificada | **409** `user_already_exists_error` ("This account is already verified") |

O link **só** vai por email, nunca na resposta. Até outubro de 2026 um endpoint antigo devolvia o link na resposta, o que permitia confirmar uma conta sem acesso ao email. Os testes `testTheLinkIsNotInTheResponse` e os de cadastro garantem que isso não volta.

## Os emails

| Email | Template | Assunto |
|---|---|---|
| confirmação (cadastro) | `templates/registration/confirmation_email.html.twig` | "Please confirm your email address" |
| reenvio | `templates/registration/resend_confirmation_email.html.twig` | o mesmo |

O remetente vem de `app.mailer.sender_address` e `app.mailer.sender_name`, em `config/services.yaml`. Em dev, todos os emails aparecem no Mailpit: <http://localhost:8025>.

> [!IMPORTANT]
> 🔀 **Gitflow:** mudar o texto de um email parece pequeno, mas é código como qualquer outro: branch `feature/`, pull request para o `develop`. Confira o email no Mailpit antes do merge.

## Onde está o código

| Peça | Arquivo |
|---|---|
| casos de uso | `src/Application/Authentication/UseCase/Register/RegisterUserUseCase.php`, `.../ResendVerification/ResendVerificationEmailUseCase.php`, `.../EmailVerification/{Verify,ValidateLink,Status}/*UseCase.php` |
| porta | `src/Application/Authentication/Port/EmailVerificationInterface.php` |
| adaptador (gera e confere o link, envia o email) | `src/Infrastructure/Security/EmailVerifier.php` |
| bloqueio de login sem verificação | `src/Infrastructure/Security/UserCheckerAuthLogin.php` |
| testes | `tests/Application/Api/Authentication/{RegistrationApiTest,EmailVerificationApiTest,ResendVerificationApiTest,UserRegistrationFlowTest}.php` |
