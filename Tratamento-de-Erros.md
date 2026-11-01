Na API, erro é **exceção**. Nenhum controller ou caso de uso captura exceção para montar resposta: elas sobem até o `ExceptionListener`, que responde sempre no mesmo formato e com o status certo.

## O formato

```json
{
  "success": false,
  "error": {
    "type": "user_validation_error",
    "message": "Multiple validation errors occurred",
    "errors": ["Email: Please provide a valid email address"],
    "action_required": "email_verification"
  }
}
```

| Campo | Quando aparece |
|---|---|
| `error.type` | sempre: identifica o erro de forma estável, para o cliente decidir o que fazer |
| `error.message` | sempre: texto legível, em inglês (passa pelo tradutor) |
| `error.errors` | só em erros de **validação**: uma linha por campo |
| `error.action_required` | só quando o cliente tem um próximo passo claro: `email_verification` (conta não verificada) ou `request_new_token` (link de troca de senha vencido) |
| `debug` | só com `APP_DEBUG=1` (dev): arquivo, linha, trace, contexto e a mensagem original quando ela foi trocada por uma genérica |

Cabeçalhos: um erro com `retry_after` no contexto (limite do TMDB ou de pedidos de troca de senha) sai com **`Retry-After: <segundos>`**.

## De onde vem cada status

O `ExceptionListener` (`src/Infrastructure/Http/EventListener/ExceptionListener.php`) trata qualquer exceção de uma requisição da API: caminho com `/api`, rota do API Platform ou requisição/resposta JSON. Ele decide assim:

1. **Exceção de domínio** (`App\Domain\Exception\DomainException` e filhas): o status é o código da exceção (400 a 599). Sem código válido, vale o padrão do tipo: validação 400, regra de negócio 422, limite 429, serviço externo 502, email 503, demais 500.
2. **Exceção HTTP do Symfony** (rota inexistente, método errado, JSON quebrado, `?page=abc`): o próprio status, com `type: "http_error"`.
3. **Qualquer outra coisa** (bug): **500** com `type: "internal_error"` e uma mensagem genérica. O detalhe vai para o log (nível `critical`) e para o Sentry, nunca para o cliente.

## As exceções de domínio

Todas ficam em `src/Domain/Exception/`.

| Exceção | `type` | Status | Exemplos de uso |
|---|---|---|---|
| `UserValidationException` | `user_validation_error` | 400 | entrada inválida (validação do Request DTO, corpo que não é JSON) |
| `ValidationException` | `validation_error` | 400 | base das exceções de validação |
| `ResetPasswordValidationException` | `reset_password_validation_error` | 400 | sem uso hoje (veja [Decisões e Pendências](Decisões-e-Pendências)) |
| `InvalidResetTokenException` | `invalid_reset_token_error` | 400 | token de troca de senha malformado, desconhecido, cancelado ou já usado |
| `InvalidVerificationLinkException` | `invalid_verification_link_error` | 400 | link de confirmação de email adulterado, vencido ou de outra conta |
| `UserNotVerifiedException` | `user_not_verified_error` | 403 | pedir troca de senha com email ainda não verificado (`action_required: email_verification`) |
| `PermissionDeniedException` | `permission_denied_error` | 403 | acessar recurso de outra pessoa (por exemplo, `requests/{userId}` de outro usuário) |
| `UserNotFoundException` | `user_not_found_error` | 404 | usuário inexistente |
| `ResetTokenNotFoundException` | `reset_token_not_found_error` | 404 | cancelar um pedido de troca de senha que não existe mais |
| `BusinessLogicException` | `business_logic_error` | 422 (`notFound` usa 404) | regra de negócio; também "filme ou pessoa não encontrado no TMDB" |
| `UserAlreadyExistsException` | `user_already_exists_error` | 409 | cadastro com email de conta já verificada, ou corrida entre dois cadastros iguais |
| `ExpiredResetTokenException` | `expired_reset_token_error` | 410 | link de troca de senha vencido (`action_required: request_new_token`) |
| `RateLimitExceededException` | `rate_limit_exceeded_error` | 429 | pedido de troca de senha barrado pelo limite do bundle, com `Retry-After` (na prática, dois pedidos quase simultâneos; veja [Troca de Senha](Troca-de-Senha)) |
| `ExternalServiceException` | `external_service_error` | 400, 502, 503 ou 504 | falha ao falar com o TMDB (tabela abaixo) |
| `EmailDeliveryException` | `email_delivery_error` | 503 | o email não pôde ser enviado |

**Mensagens que o cliente nunca vê:**
- `EmailDeliveryException` sai como "Email delivery failed. Please try again later or contact support.";
- `ExternalServiceException` sai como "External service temporarily unavailable. Please try again later.".

O texto original (com detalhe de SMTP ou do TMDB) fica no log e no bloco `debug`.

### Erros do TMDB

O `TmdbApiService` traduz cada falha do HttpClient numa exceção de domínio:

| O TMDB respondeu… | A API responde |
|---|---|
| 404 num recurso (filme, pessoa) | **404** `business_logic_error` ("Movie with identifier "X" not found") |
| 401 ou 403 (token do TMDB recusado) | **502** `external_service_error` (confira o `TMDB_TOKEN`) |
| 429 (limite) | **503** `external_service_error`, com `Retry-After` quando o TMDB informa |
| outro 4xx | **400** `external_service_error` |
| 5xx ou redirecionamento | **502** |
| corpo que não é JSON válido | **502** |
| sem conexão (DNS, rede, TLS) | **503** |

## Erros que não passam pelo listener

| Caso | Formato |
|---|---|
| **401 do JWT** (token ausente, vencido ou inválido) e **login recusado** | formato do Lexik: `{"code": 401, "message": "JWT Token not found"}`, `"Expired JWT Token"`, `"Invalid credentials."`, ou a mensagem de conta não verificada. O firewall responde antes do controller |
| caminho **fora** da API (por exemplo `/qualquer-coisa`) | página de erro padrão do Symfony. O listener só trata requisições da API ou JSON |

## Log

| Status | Nível | Trace |
|---|---|---|
| 5xx | `error` (`critical` para exceções que não são de domínio) | sempre |
| 4xx | `warning` | só em debug |

Em prod, erros também vão para o **Sentry** (`config/packages/sentry.yaml`).

## Como criar um erro novo

0. **Abra o branch** pelo Gitflow (`git flow feature start …`): um tipo de erro novo muda o contrato da API.
1. **Precisa mesmo de uma classe nova?** Se uma exceção existente descreve o caso, acrescente um construtor nomeado a ela (`UserNotFoundException::withEmail()`…).
2. **Classe nova:** em `src/Domain/Exception/`, estendendo a base certa (`ValidationException`, `BusinessLogicException` ou `DomainException`), com `getErrorType()` em snake_case terminado em `_error` e o código HTTP padrão no construtor.
3. **Se o cliente tem um próximo passo**, acrescente o `action_required` no `match` do `ExceptionListener::domainErrorResponse()`.
4. **Documente a resposta** em toda EntryPoint que pode devolvê-la (`ErrorResponseSchema` com `type` e `message` reais).
5. **Teste:** um caso no teste de API da rota e, se a regra de status for nova, no `ExceptionListenerTest`.
