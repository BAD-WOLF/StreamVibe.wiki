Toda entrada é validada **no caso de uso**, pelas regras declaradas no **Request DTO**. O controller só lê a requisição e monta o DTO; ele não valida nada.

## Onde as regras ficam

No próprio Request DTO, como atributos do Symfony Validator:

```php
final class RegisterUserRequest {
    public function __construct(
        #[Assert\NotBlank(message: 'Email cannot be blank')]
        #[Assert\Email(message: 'Please provide a valid email address')]
        #[Assert\Length(max: 180, maxMessage: 'Email cannot be longer than {{ limit }} characters')]
        public private(set) string $email { get => $this->email; },

        #[NewPassword]
        public private(set) string $password { get => $this->password; },

        #[Assert\IsTrue(message: 'You must agree to the terms and conditions')]
        public private(set) bool $agreeTerms = false { get => $this->agreeTerms; },
    ) {}
}
```

Nas rotas com corpo, esse mesmo DTO é o `input:` da EntryPoint. O Swagger documenta exatamente as regras que valem (`minLength: 12`, `format: email`…). Uma fonte só.

### Regras reaproveitáveis

Quando a mesma regra aparece em mais de um lugar, ela vira uma constraint própria:

| Constraint | Onde | Regra |
|---|---|---|
| `NewPassword` | `src/Application/Authentication/Shared/Validation/NewPassword.php` | obrigatória, 12 a 4096 caracteres, força mínima média (`PasswordStrength`) e fora das listas de senhas vazadas (`NotCompromisedPassword`, que consulta o haveibeenpwned; desligada nos testes em `config/packages/validator.yaml`). Usada no cadastro **e** na troca de senha, para as duas aceitarem exatamente as mesmas senhas |
| `LanguageCode` | `src/Application/Shared/Validation/LanguageCode.php` | o `?language=` do TMDB: `pt`, `pt-BR`, `en-US`… (`^[a-z]{2}(-[A-Z]{2})?$`) |
| `ImageEndpoint` | `src/Application/Image/Shared/Validation/ImageEndpoint.php` | o nome do arquivo de imagem do TMDB (letras, números, `_`, `.` e `-`, com extensão de imagem) |

## Quem valida

O caso de uso chama o `RequestValidator` logo no começo de `execute()`:

```php
$this->requestValidator->validate($request, 'person_external_ids_request', ['person_id' => $request->personId]);
```

- O segundo argumento é um nome para o log; o terceiro, contexto extra para o log.
- Se houver violações, ele lança `UserValidationException::multipleValidationErrors()`, que vira **400**:

```json
{
  "success": false,
  "error": {
    "type": "user_validation_error",
    "message": "Multiple validation errors occurred",
    "errors": ["Password: Password must be at least 12 characters long", "Agree_terms: You must agree to the terms and conditions"]
  }
}
```

Cada item de `errors` é `<Campo>: <mensagens>`:
- o campo é o nome da propriedade em snake_case, com a primeira letra maiúscula (`agreeTerms` vira `Agree_terms`);
- várias mensagens do mesmo campo saem juntas, separadas por `; `.

## Corpo JSON: sempre pelo `JsonBody`

`src/Infrastructure/Http/Request/JsonBody.php` lê o corpo com tipos garantidos. Use-o em **todo** controller que recebe JSON:

```php
$body = JsonBody::fromRequest($request);

$response = $this->registerUserUseCase->execute(new RegisterUserRequest(
    email: $body->string("email"),
    password: $body->string("password"),
    agreeTerms: $body->bool("agreeTerms"),
));
```

| Situação | Resultado |
|---|---|
| corpo que não é JSON, ou é uma lista (`[...]`) | 400 `user_validation_error`, mensagem "Invalid request body" |
| campo ausente em `string()` | `""`: o `NotBlank` do DTO responde com a mensagem certa |
| campo com tipo errado (`{"email": 123}`) | 400 com "This value should be of type string." |
| `bool()` com `"true"`, `"1"`, `"yes"`, `1`… | aceito (`FILTER_VALIDATE_BOOL`); outra coisa dá 400 |

**Por quê:** antes, cada controller fazia `json_decode` e `$data["campo"] ?? ""`. Com `strict_types`, um tipo errado virava `TypeError` no construtor do DTO, ou seja, **500**.

## Parâmetros de caminho e de query

- **Caminho:** o requisito de rota filtra antes do controller. Ids usam `RouteRequirement::INTEGER` (`\d{1,18}`); algo que não casa dá **404**, não 500. O controller recebe o valor tipado (`int $movieId`), e o DTO valida a faixa (por exemplo, 1 a 999999999).
- **Query:** lida no controller (`$request->query->getInt("page", 1)`, `$request->query->get("language") ?: null`) e validada pelo DTO. Se o valor não converte para inteiro (`?page=abc`), o próprio Symfony responde **400** (`http_error`).

## Checklist para entrada nova

- [ ] Você está num branch `feature/` ou `bugfix/` aberto pelo Gitflow, e não no `develop`.
- [ ] A regra está no Request DTO, com mensagem em inglês clara?
- [ ] Se já existe uma constraint para isso (`NewPassword`, `LanguageCode`, `ImageEndpoint`), ela foi reaproveitada?
- [ ] O controller usa `JsonBody` (corpo) ou parâmetros tipados (caminho)?
- [ ] O caso de uso chama o `RequestValidator` antes de qualquer outra coisa?
- [ ] Há teste de API para entrada inválida (tipo errado, vazio, fora da faixa)?
