O auto-mapping transforma o **Response DTO** que o caso de uso devolve no **corpo JSON** da resposta, sempre com o mesmo envelope:

```json
{ "success": true, "data": { ...o Response DTO inteiro... }, "message": "..." }
```

A mesma classe que produz o JSON (o **Output**) é a que o Swagger documenta. Por isso documentação e resposta não se separam, e o `OpenApiContractTest` garante isso.

## As peças

```mermaid
flowchart LR
    UC["UseCase"] -- "Response DTO" --> CT["Controller<br/>mapToJsonResponse()"]
    CT --> REG["OutputMapperRegistry"]
    REG -- "acha o mapper do DTO" --> GM["GenericOutputMapper"]
    GM -- "new Output(data: dto, message: dto.message)" --> OUT["Output (#[AutoMapFromDto])"]
    OUT -- "Serializer (respeita SerializedName e Ignore)" --> JSON[["JSON"]]
    PASS["OutputMapperDiscoveryPass<br/>(na compilação do container)"] -. registra .-> REG
```

| Peça | Arquivo | Papel |
|---|---|---|
| `#[AutoMapFromDto(XResponse::class)]` | `src/Infrastructure/ApiPlatform/Shared/Attribute/AutoMapFromDto.php` | marca o Output e diz de qual DTO ele vem |
| Output | `src/Infrastructure/ApiPlatform/<Módulo>/<Funcionalidade>/Model/<Caso>Output.php` | o corpo de sucesso: `success` (sempre `true`), `data` (o DTO) e `message` |
| `OutputMapperDiscoveryPass` | `src/Infrastructure/DependencyInjection/OutputMapperDiscoveryPass.php` | na compilação do container, varre `src/Infrastructure/ApiPlatform/**/{Model,Mapper}/` e registra um mapeador por Output, com a tag `app.output_mapper` |
| `GenericOutputMapper` | `src/Infrastructure/ApiPlatform/Shared/Mapper/GenericOutputMapper.php` | cria o Output: o parâmetro do construtor **tipado como a classe do DTO** recebe o DTO inteiro, e os outros parâmetros (`message`) são lidos do DTO pelo nome |
| `OutputMapperRegistry` | `src/Infrastructure/ApiPlatform/Shared/Mapper/OutputMapperRegistry.php` | o índice "classe do DTO → mapeador" |
| `OutputMappingTrait` | `src/Infrastructure/ApiPlatform/Shared/Trait/OutputMappingTrait.php` | usado pelos controllers: recebe o registry por um setter `#[Required]` e oferece `mapToJsonResponse()` |

## Como um Output é escrito

```php
#[AutoMapFromDto(GetPersonExternalIdsResponse::class)]
final readonly class GetPersonExternalIdsOutput {
    /**
     * Sempre true nesta classe (erros saem do ExceptionListener).
     */
    public bool $success;

    public function __construct(
        public GetPersonExternalIdsResponse $data,
        public ?string $message = null,
    ) {
        $this->success = true;
    }
}
```

E no DTO, a mensagem fica de fora de `data`:

```php
#[Ignore]
public private(set) ?string $message = null { get => $this->message; },
```

## Regras

1. **Um Response DTO, um Output.** Um Output pode servir a mais de uma rota quando elas devolvem a mesma coisa: o `GetImageOutput` é usado por `GET /image/{size}/{endpoint}` e por `GET /image/{endpoint}`.
2. **O Output fica numa pasta `Model/`** dentro de `src/Infrastructure/ApiPlatform`. Fora dela, o compiler pass não o encontra.
3. **O que vai em `data` é decidido no DTO**, não no Output:
   - propriedade pública vai;
   - `#[Ignore]` não vai;
   - `#[SerializedName('snake_case')]` define o nome da chave.
4. **Nada de `fieldMap`, `toArray()` ou montar array à mão.** Se o JSON precisa mudar, mude o DTO. A opção `fieldMap` existe no atributo, mas nenhum Output a usa: o DTO inteiro vai em `data`.
5. **Mapeamento estrito.** Se o DTO não tem Output registrado, `mapToJsonResponse()` lança `RuntimeException` ("Cannot map DTO of type ... No mapper registered."), e isso vira 500 com log. Não existe fallback.

> [!IMPORTANT]
> 🔀 **Gitflow:** mudar o DTO de resposta é mudar o **contrato** da API. Vai num branch `feature/` (ou `hotfix/`, se o JSON de produção está errado), com o `OpenApiContractTest` verde, uma linha no [Histórico de Mudanças](Histórico-de-Mudanças) e o [Frontend](Frontend) avisado.

## Como depurar

| Pergunta | Como responder |
|---|---|
| Quais mapeamentos existem? | em dev, abra `GET http://localhost:8000/test/mapping`; ou rode `docker compose exec app php bin/console debug:container --tag=app.output_mapper` |
| Por que deu "No mapper registered"? | falta `#[AutoMapFromDto]` no Output, o Output está fora de uma pasta `Model/`, ou o cache está velho (`cache:clear`) |
| O Swagger mostra um campo que o JSON não tem, ou o contrário | o `OpenApiContractTest` deveria pegar; confira `#[Ignore]` e `#[SerializedName]` no DTO |
| Uma lista aparece no Swagger como lista de `string` | a propriedade é virtual (calculada) e o tipo dos itens está em `@return`. Use `@var list<Classe>` (veja [Convenções de Código](Convenções-de-Código)) |

## Como era antes (out/2026)

Até a revisão de outubro de 2026, o setter do trait não tinha `#[Required]` e nada o chamava. O registry nunca chegava aos controllers, e toda resposta saía de um fallback com o `toArray()` de cada DTO. Os Outputs só alimentavam o Swagger, que documentava formatos diferentes dos reais.

Hoje o mapeamento é obrigatório e estrito, e o formato `{success, data, message}` vale para as 30 rotas. A lista do que mudou para os clientes está no [Histórico de Mudanças](Histórico-de-Mudanças).
