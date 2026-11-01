As regras de forma do código. A regra geral vem da [Filosofia do Projeto](Filosofia-do-Projeto): **copie a forma do arquivo vizinho equivalente**. Esta página detalha essa forma.

## Idiomas

| O quê | Idioma |
|---|---|
| identificadores (classes, métodos, variáveis, rotas) | inglês |
| docblocks e comentários `NOTA` | português |
| mensagens da API (`$translator->trans('...')`) | inglês: a chave é a própria frase |
| textos do Swagger (`summary`, `description`, respostas) | inglês |
| mensagens de commit | inglês, no formato `tipo: emoji descrição` (`feat: 🎸 …`; veja [Git e Contribuição](Git-e-Contribuição#commits)) |
| esta wiki | português |

## Nomes

O nome de tudo vem do **caso de uso**: verbo + coisa. Exemplos: `GetPopularMovies`, `SearchMovies`, `RegisterUser`, `RequestPasswordReset`, `ConfirmPasswordReset`, `GetPersonExternalIds`.

| Peça | Nome | Exemplo |
|---|---|---|
| caso de uso | `<Caso>UseCase` | `GetPersonExternalIdsUseCase` |
| entrada | `<Caso>Request` | `GetPersonExternalIdsRequest` |
| saída | `<Caso>Response` | `GetPersonExternalIdsResponse` |
| item de lista | substantivo do domínio | `MovieListItem`, `CastMember`, `MovieVideo`, `PersonImage` |
| controller | `<Caso>Controller` | `GetPersonExternalIdsController` |
| rota + Swagger | `<Caso>EntryPoint` | `GetPersonExternalIdsEntryPoint` |
| corpo de sucesso | `<Caso>Output` | `GetPersonExternalIdsOutput` |
| pasta da funcionalidade | `<Módulo>/<Funcionalidade>` | `Person/ExternalIds`, `ResetPassword/Confirm` |
| nome da rota | `<método>_<coisa>` em snake_case | `get_person_external_ids`, `post_register` |
| `operationId` | PascalCase | `GetPersonExternalIds` |

Exceções que existem de propósito, para não quebrar clientes:
- algumas rotas e operationIds antigos foram mantidos (`registerUser`, `ResetPasswordSolicitation`, `api_verify_email`);
- todo nome novo segue a tabela.

## PHP

- Todo arquivo começa com `declare(strict_types=1);` (há as duas grafias, `strict_types=1` e `strict_types = 1`: siga a do vizinho).
- Classes são `final`. Serviços e casos de uso são `final readonly class`.
- Injeção sempre pelo construtor, com promoção de propriedade (`private SomeService $service`).
- Ao chamar construtores e fábricas com mais de um argumento, use **argumentos nomeados**: `GetPopularMoviesResponse::success(movies: ..., page: ...)`.
- Vírgula no fim de listas de argumentos em várias linhas.
- Recursos do PHP 8.4 são bem-vindos e já são usados: *property hooks*, `private(set)`, `new Foo()->bar()` sem parênteses extras.
- Nunca use `\d+` em requisito de rota: use `RouteRequirement::INTEGER` (`\d{1,18}`). Um id gigante casaria com a rota e estouraria o `int` do controller (500).

## DTOs (Application)

### Request

```php
final class GetPersonExternalIdsRequest {
    /**
     * @param int $personId
     */
    public function __construct(
        #[Assert\NotBlank(message: 'Person ID cannot be blank')]
        #[Assert\Range(notInRangeMessage: "Person ID must be between {{ min }} and {{ max }}", min: 1, max: 999999999)]
        public private(set) int $personId {
            /**
             * @return int
             */ get => $this->personId;
        },
    ) {
    }
}
```

- Propriedades promovidas `public private(set)`, com hook `get` e o docblock `@return` dentro do hook.
- As regras ficam como atributos do Validator **na própria propriedade**.
- Regras repetidas viram constraint reaproveitável, como `NewPassword`, `LanguageCode` e `ImageEndpoint`.

### Response

- Mesma forma do Request. Tem um construtor nomeado para o caso de sucesso, `success(...)`, e outros quando o caso de uso tem mais de um desfecho (por exemplo `valid(...)`).
- **As propriedades públicas são o `data` do JSON.** O que não deve ir para o JSON leva `#[Ignore]`: a `message` vai no envelope, fora de `data`.
- **Campo nosso** fica em camelCase com `#[SerializedName('snake_case')]` (`personId` → `person_id`). **Campo que vem do TMDB como está** mantém o nome do TMDB na propriedade (`imdb_id`, `poster_path`).
- **Campo calculado** é uma propriedade virtual (hook sem armazenamento), por exemplo `trailers` filtrando `videos`. Se for array, o tipo dos itens vai em **`@var list<Classe>`** no docblock da propriedade; com `@return` o Swagger documenta o tipo errado.
- Não tem `toArray()`, getters de compatibilidade, nem `success`/`errors` dentro do DTO. O envelope é do Output.

### Model (itens de lista)

`Response/Model/*.php`: classes simples com propriedades promovidas `public private(set)` e os nomes do TMDB (`file_path`, `vote_average`), mais as URLs prontas (`url_w500`, `poster_url`).

## Controllers (Infrastructure/Http)

```php
#[AsController]
final class GetPersonExternalIdsController extends AbstractController
{
    use OutputMappingTrait;

    public function __construct(
        private readonly GetPersonExternalIdsUseCase $getPersonExternalIdsUseCase,
    ) {}

    public function __invoke(int $personId): JsonResponse
    {
        $response = $this->getPersonExternalIdsUseCase->execute(
            new GetPersonExternalIdsRequest(personId: $personId),
        );

        return $this->mapToJsonResponse(dto: $response, status: 200);
    }
}
```

- Um controller por caso de uso, com `__invoke`.
- **Sem `#[Route]`**: a rota vem do EntryPoint.
- **Sem `try/catch`**: a exceção sobe para o `ExceptionListener`.
- **Sem regra de negócio e sem validação**: isso é do UseCase.
- Parâmetros de caminho entram como argumentos tipados (`int $personId`), query por `$request->query`, e corpo JSON **sempre** por `JsonBody::fromRequest($request)` (veja [Validação](Validação)).
- A resposta sai por `mapToJsonResponse()`.

## EntryPoints e Outputs (Infrastructure/ApiPlatform)

**EntryPoint:** classe vazia `final class <Caso>EntryPoint {}` com `#[ApiResource(...)]`.
- `formats: ['json' => ['application/json']]` e, na operação, `errors: []`.
- `name:` com o nome da rota, `controller:`, `output:` e `input:` (o Request DTO, só nas rotas com corpo).
- `requirements` com as constantes de `RouteRequirement`.
- `openapi: new Operation(...)` com operationId, tags, `summary`, `description`, `parameters` (com as constantes de `ParameterSchema`) e **todas** as respostas de erro que a rota pode dar, usando `ErrorResponseSchema` e `UnauthorizedSchema`.

**Output:**

```php
#[AutoMapFromDto(GetPersonExternalIdsResponse::class)]
final readonly class GetPersonExternalIdsOutput {
    public bool $success;

    public function __construct(
        public GetPersonExternalIdsResponse $data,
        public ?string $message = null,
    ) {
        $this->success = true;
    }
}
```

O docblock do Output mostra um exemplo do JSON. Veja [Auto-Mapping](Auto-Mapping).

## Exceções

- Ficam em `src/Domain/Exception`, estendem `DomainException` (ou uma subclasse) e têm `getErrorType()`.
- São criadas por **construtores nomeados** que dizem o que aconteceu: `UserNotFoundException::withId($id)`, `BusinessLogicException::notFound('Person', $id)`, `PermissionDeniedException::notOwner(...)`.
- Veja [Tratamento de Erros](Tratamento-de-Erros).

## Docblocks

- **Toda classe** tem um docblock dizendo o que ela é e para que serve, em português, citando a rota quando for o caso: "Corpo de sucesso de GET /{_locale}/api/person/{personId}/external/ids".
- **Todo método público** tem `@param` (com o tipo completo, FQCN, alinhado), `@return` e `@throws` das exceções de domínio que podem sair.
- Explique o **porquê**, não o óbvio.

## Comentários `NOTA`

Toda mudança relevante deixa uma nota no próprio arquivo, no docblock da classe ou junto do trecho:

```php
/**
 * ...
 * NOTA (out/2026): era Auth/Register/RegisterEntryPoint; a pasta Auth virou
 * Authentication (espelhando Application/Authentication) e a classe foi
 * renomeada para espelhar o RegisterUserUseCase.
 */
```

- Formato: `NOTA (<mês abreviado>/<ano>):`, com o mês em português minúsculo (`jan`, `fev`, `mar`, `abr`, `mai`, `jun`, `jul`, `ago`, `set`, `out`, `nov`, `dez`).
- Diga **o que era, o que mudou e por quê**. Várias mudanças viram uma lista com `-`.
- Notas antigas ficam: são o histórico do arquivo.
- A `NOTA` não substitui a mensagem de commit, e vice-versa: o commit diz **o que** mudou naquele ponto da história; a `NOTA` fica no arquivo e explica **por que** o código tem a forma atual.
- Em testes, há também notas numeradas (`NOTA 1:`, `NOTA 2:`) explicando escolhas do teste.
- Também vale em YAML (`# NOTA (out/2026): ...`) e nos Dockerfiles.

## Mensagens e traduções

- Toda mensagem para o cliente passa por `$this->translator->trans('Frase em inglês')`. A chave **é** a frase.
- Parâmetros usam chaves com chaves: `trans('Filtered by: {filter}', ['{filter}' => $filter])`.
- O componente de tradução tem um patch (`patches/`, aplicado pelo `cweagans/composer-patches`) para chaves aninhadas separadas por espaço, e não por ponto.
- Ainda não existem catálogos em `translations/` (veja [Decisões e Pendências](Decisões-e-Pendências)).

## Log

- Use `Psr\Log\LoggerInterface`: `info` no sucesso de operações relevantes, `warning` em situações esperadas (não encontrado, cliente errado) e `error` em falhas.
- Mande **contexto** em array (`['person_id' => $id]`), nunca concatenado na mensagem.
- **Nunca** registre segredos, senhas ou tokens.

## O que não fazer

- **Não comece a escrever código fora de um branch do Gitflow.** Primeiro `git flow feature start <nome>` (ou `bugfix`), a partir do `develop` atualizado; o resto desta página vem depois. Veja [Git e Contribuição](Git-e-Contribuição).
- **Não use os `make:*` do MakerBundle sem adaptar.** Eles geram `src/Controller` com `#[Route]` e entidades com atributos do Doctrine, o oposto da arquitetura daqui.
- **Não ponha Symfony nem Doctrine no Domain.**
- **Não devolva array cru como resposta da API.** Sempre Response DTO + Output.
- **Não escreva `catch (\Exception)` em controller nem em caso de uso** para "garantir". Deixe a exceção de domínio subir.
- **Não duplique informação no JSON.**
