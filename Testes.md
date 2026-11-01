Os testes rodam num stack Docker próprio, isolado do dev, e em **três suítes, uma de cada vez**. Esta página explica como rodar, o que cada suíte garante e como escrever um teste novo no padrão do projeto.

## A regra: uma suíte de cada vez

```bash
./run-tests.sh all
```

O script sobe o stack de teste, se precisar, e roda **Unit**, **Integration** e **Application**, nesta ordem, cada uma num PHPUnit separado. É assim que se roda, na sua máquina e no CI.

> [!WARNING]
> **Não rode o PHPUnit sem `--testsuite`.** O `phpunit.dist.xml` tem, além das três suítes, a `All` (a pasta `tests/` inteira) e a `Safe` (`Unit` + `SimpleRepositoryTest`). Sem `--testsuite`, o PHPUnit carrega todas, e os arquivos que aparecem em mais de uma geram um aviso cada. O resultado vira "OK, but there were issues!", com dezenas de avisos que parecem falha e escondem os avisos de verdade.

## Rodar

| Para | Comando |
|---|---|
| tudo, suíte por suíte | `./run-tests.sh all` |
| uma suíte | `./run-tests.sh unit` · `./run-tests.sh integration` · `./run-tests.sh api` (a `api` é a suíte `Application`) |
| parar no primeiro erro / um teste por linha / com cobertura | `-s` · `-v` (testdox) · `-c` |
| uma suíte, direto no PHPUnit | `docker compose -f compose.test.yaml exec app vendor/bin/phpunit --testsuite=Unit` |
| um arquivo | `docker compose -f compose.test.yaml exec app vendor/bin/phpunit tests/Application/Api/Person/PersonApiTest.php` |
| um teste pelo nome | `docker compose -f compose.test.yaml exec app vendor/bin/phpunit --testsuite=Application --filter testUnknownPersonIsA404` |

**Cobertura** (`-c`): o relatório HTML fica em `var/coverage`, **dentro** do contêiner. Para trazê-lo:

```bash
docker compose -f compose.test.yaml cp app:/app/var/coverage ./var/coverage
```

### O stack de teste

| Para | Comando |
|---|---|
| subir (o script já faz isso) | `docker compose -f compose.test.yaml up -d --wait` |
| subir reconstruindo a imagem | `docker compose -f compose.test.yaml up --build -d --wait` |
| derrubar | `docker compose -f compose.test.yaml down` |

**Precisa de rebuild** quando muda `phpunit.dist.xml`, `.env*`, `composer.*`, os Dockerfiles ou o entrypoint. `src/`, `config/`, `templates/`, `translations/` e `tests/` são montados, e `migrations/` é montada só leitura. Detalhes em [Docker e Ambientes](Docker-e-Ambientes#teste-composetestyaml).

## As suítes

| Suíte | Pasta | O que garante | Banco | Internet (TMDB) | Testes (nov/2026) |
|---|---|---|---|---|---|
| **Unit** | `tests/Unit` | classes isoladas, com dublês: casos de uso de troca de senha e de reenvio, `MovieListItemMapper`, `TmdbApiService` (com `MockHttpClient`), `ExceptionListener`, `JsonBody`, `User`, `ImageSize`… | não | não | 104 |
| **Integration** | `tests/Integration` | os repositórios Doctrine contra o PostgreSQL de teste | sim | não | 24 |
| **Application** | `tests/Application` | a API de verdade: requisição HTTP pelo kernel, firewall, banco e JSON real, rota a rota | sim | **sim**, nas rotas de filmes, pessoas e imagens | 183 |

Total: **311 testes**. A suíte `Application`, por pasta: autenticação 74, segurança 25, contrato OpenAPI 7, imagens 27, filmes 40, pessoas 10.

> [!NOTE]
> Os testes de filmes, pessoas e imagens chamam o **TMDB de verdade**, com o token do cofre de teste. Sem internet, eles falham com 503 (`external_service_error`). As outras suítes e os testes de conta não dependem de rede.

## O ambiente dos testes

Tudo isto é automático; vale saber para entender um resultado estranho:

| O quê | Como | Onde |
|---|---|---|
| ambiente | `APP_ENV=test`, forçado | `phpunit.dist.xml` |
| email | `MAILER_DSN=null://null`, forçado: nada é enviado, e os testes leem os emails pelo coletor do Symfony (`assertEmailCount`, `getMailerMessage`) | `phpunit.dist.xml` |
| JWT | um par de chaves só de teste, gerado em `var/jwt-test/` pelo `tests/bootstrap.php`, com a passphrase `test` | `phpunit.dist.xml` e `tests/bootstrap.php` |
| banco | `app_test` em memória: começa vazio a cada subida do stack e recebe as migrations do entrypoint | `compose.test.yaml` |
| isolamento | cada teste roda numa transação desfeita no fim (DAMA DoctrineTestBundle) | `phpunit.dist.xml` (extensão) |
| senha vazada | a checagem no haveibeenpwned (`NotCompromisedPassword`) fica **desligada** | `config/packages/validator.yaml` |
| hash de senha | custo mínimo, para os testes ficarem rápidos | `config/packages/security.yaml` (`when@test`) |
| CORS | `*` | `phpunit.dist.xml` |

> [!NOTE]
> Um `phpunit.xml` na raiz (arquivo local, fora do git) tem **prioridade** sobre o `phpunit.dist.xml` quando você roda o PHPUnit fora do contêiner. Dentro do stack de teste ele não existe (está no `.dockerignore`).

## Os testes que guardam as regras do projeto

| Teste | O que ele não deixa quebrar |
|---|---|
| `tests/Application/Api/OpenApi/OpenApiContractTest.php` | **o contrato:** nas rotas que não dependem do TMDB, os campos documentados no Swagger são exatamente os da resposta real, e os do corpo são os que o controller lê. Em todas as operações, o `_locale` está documentado e toda lista diz o que contém |
| `tests/Application/Api/Security/ApiAccessControlTest.php` | **o acesso:** cada rota protegida responde 401 sem token; locale desconhecido dá 404; as rotas de conta, o Swagger e o `/health` são públicos; o `/test/mapping` não existe fora de dev |
| `tests/Unit/Infrastructure/Http/EventListener/ExceptionListenerTest.php` | **o formato e o status dos erros** (veja [Tratamento de Erros](Tratamento-de-Erros)) |
| `tests/Unit/Application/Image/Shared/ImageSizeTest.php` | as três listas de tamanhos de imagem sempre iguais |

## Escrever um teste

### Onde

Espelhando o código:
- **teste de API** de uma funcionalidade: `tests/Application/Api/<Módulo>/<Módulo>ApiTest.php` (por exemplo `PersonApiTest.php`);
- **teste unitário** de uma classe: o mesmo caminho dela, a partir de `tests/Unit` (`src/Application/Movie/Shared/MovieListItemMapper.php` → `tests/Unit/Application/Movie/Shared/MovieListItemMapperTest.php`).

### As ferramentas (`tests/Helper/`)

| Helper | Para quê |
|---|---|
| `UserTestBuilder` | cria usuários: `UserTestBuilder::create()->withEmail('a@example.com')->withPassword('x')->verified()->build()`. Também tem `asAdmin()`, `withRoles()`, `buildMany()` e `createUnverified()` |
| `ApiAuthenticationTrait` | `authenticateClient($client, $user)` manda as próximas requisições com um JWT real; `unauthenticateClient($client)` volta a ser anônimo. O usuário precisa estar **salvo no banco**, porque o firewall o recarrega a cada requisição |
| `ApiRequestTrait` | `postJson($client, $uri, $body)`, `responseData($client)` (o JSON decodificado) e `assertApiError($client, $status, $type)` (confere status, `success: false` e `error.type`) |
| `DatabaseTestTrait` | `setupTestDatabase()` / `teardownTestDatabase()`, `countEntities()`, `assertEntityCount()`… |

### O molde de um teste de API

```php
final class PersonApiTest extends WebTestCase
{
    use DatabaseTestTrait;
    use ApiAuthenticationTrait;
    use ApiRequestTrait;

    private KernelBrowser $client;

    protected function setUp(): void
    {
        $this->client = static::createClient();
        $this->entityManager = static::getContainer()->get("doctrine")->getManager();
        $this->setupTestDatabase();

        $user = UserTestBuilder::create()->withEmail("people@example.com")->withPassword("hashed_password_123")->verified()->build();
        $this->entityManager->getRepository(User::class)->save($user);

        $this->authenticateClient($this->client, $user);
    }

    protected function tearDown(): void
    {
        $this->teardownTestDatabase();
        parent::tearDown();
    }

    public function testExternalIds(): void
    {
        $this->client->request("GET", "/pt_BR/api/person/287/external/ids");

        $this->assertResponseIsSuccessful();
        $data = $this->responseData($this->client)["data"];
        $this->assertSame(287, $data["person_id"]);
    }

    public function testUnknownPersonIsA404(): void
    {
        $this->client->request("GET", "/pt_BR/api/person/999999999/details");

        $this->assertApiError($this->client, Response::HTTP_NOT_FOUND, "business_logic_error");
    }
}
```

### O que todo endpoint novo precisa ter coberto

- [ ] **sucesso**, conferindo as **chaves** de `data` (`assertSame([...], array_keys($data))`), não só o status;
- [ ] **validação**: entrada inválida dá 400 com o `type` certo (um `#[DataProvider]` cobre vários casos de uma vez);
- [ ] **não encontrado**, se o recurso pode não existir;
- [ ] **segurança**: a rota entrou no `protectedRouteProvider` do `ApiAccessControlTest` (ou no `publicRouteProvider`, se for pública);
- [ ] **contrato**: se a rota não depende do TMDB, um caso no `OpenApiContractTest`.

Bug corrigido vem com o teste que o teria pegado.

> [!IMPORTANT]
> 🔀 **Gitflow:** rode `./run-tests.sh all` **antes** de abrir o pull request, no seu branch `feature/` ou `bugfix/`. O CI não roda no push de branches com `/` no nome; ele roda quando o PR é aberto para o `develop`. Se você só descobrir a falha ali, ela já está na fila de revisão de alguém. E nunca "conserte" um teste quebrado com um commit direto no `develop`: a correção também é um branch.

## Testes no CI

O GitHub Actions roda as mesmas três suítes, em passos separados, com `--no-coverage`. Veja [CI/CD e Deploy](CI-CD-e-Deploy).

No CI, os 9 testes do `SimpleRepositoryTest` são **pulados**. Eles procuram o banco no host `database`, que é o nome do serviço no Docker; no runner, o Postgres responde em `127.0.0.1`. O `UserRepositoryTest` cobre os mesmos repositórios pelo kernel e roda normalmente.
