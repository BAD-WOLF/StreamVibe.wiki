Passo a passo das tarefas que aparecem de tempos em tempos. Toda receita começa pelo **branch**: nenhuma delas é pequena demais para o Gitflow.

> [!IMPORTANT]
> 🔀 **Gitflow:** em todas as receitas abaixo, a linha **Branch** vem antes de qualquer comando. O padrão é `git checkout develop && git pull origin develop && git flow feature start <nome>`, e o trabalho termina num pull request para o `develop`. Se o problema já está **em produção**, troque por `git flow hotfix start <x.y.z>` (a partir do `master`). Veja [Git e Contribuição](Git-e-Contribuição).

## Índice

| Receita | |
|---|---|
| [Adicionar ou atualizar uma dependência](#adicionar-ou-atualizar-uma-dependência) | Composer, dentro do Docker |
| [Nova chamada ao TMDB](#nova-chamada-ao-tmdb) | porta + adaptador + teste |
| [Nova variável de ambiente ou segredo](#nova-variável-de-ambiente-ou-segredo) | `.env`, cofres, compose e Platform.sh |
| [Nova migration](#nova-migration) | mapeamento XML + `doctrine:migrations:diff` |
| [Novo tipo de erro](#novo-tipo-de-erro) | exceção de domínio |
| [Nova regra de validação reaproveitável](#nova-regra-de-validação-reaproveitável) | constraint `Compound` |
| [Mudar o texto de um email](#mudar-o-texto-de-um-email) | templates Twig |
| [Traduzir as mensagens da API](#traduzir-as-mensagens-da-api) | catálogos em `translations/` |
| [Novo tamanho de imagem](#novo-tamanho-de-imagem) | `ImageSize` |
| [Atualizar o submódulo do front ou da wiki](#atualizar-o-submódulo-do-front-ou-da-wiki) | ponteiro do submódulo |
| [Dar `ROLE_ADMIN` a alguém](#dar-role_admin-a-alguém) | SQL |
| [Rodar um comando do Symfony em produção](#rodar-um-comando-do-symfony-em-produção) | Platform.sh e Docker |
| [Publicar uma versão](#publicar-uma-versão) | `git flow release` |
| [Corrigir produção às pressas](#corrigir-produção-às-pressas) | `git flow hotfix` |

## Adicionar ou atualizar uma dependência

**Branch:** `git flow feature start add-<pacote>` (ou `update-<pacote>`).

O `composer.json` e o `composer.lock` **não** são montados no contêiner: eles entram na imagem no build. Por isso:

1. **Rode o Composer dentro do contêiner de dev:**
   ```bash
   docker compose exec app composer require vendor/pacote          # dependência da aplicação
   docker compose exec app composer require --dev vendor/pacote    # só para dev e testes
   docker compose exec app composer update vendor/pacote           # atualizar uma
   ```
2. **Traga os arquivos de volta para a sua pasta:**
   ```bash
   docker compose cp app:/app/composer.json ./composer.json
   docker compose cp app:/app/composer.lock ./composer.lock
   docker compose cp app:/app/symfony.lock ./symfony.lock
   ```
   Se o pacote tem receita do Symfony Flex, a saída do Composer lista o que ela criou ou mudou. O que está em `config/` e `src/` já aparece na sua pasta (são montados). Arquivo de fora, como `.env` ou `.gitignore`, traga também com `docker compose cp`.
3. **Reconstrua e teste:**
   ```bash
   docker compose up --build -d
   docker compose -f compose.test.yaml up --build -d --wait
   ./run-tests.sh all
   ```
4. **Commit** (`chore: 🤖 add vendor/pacote`) com `composer.json`, `composer.lock`, `symfony.lock` e os arquivos da receita. Depois, pull request.

> [!NOTE]
> - **Atualizações de rotina** chegam sozinhas, por PR do Dependabot, toda semana (veja [CI/CD e Deploy](CI-CD-e-Deploy#dependabot-githubdependabotyml)).
> - **O `symfony/translation` tem patches** (`patches/`, aplicados pelo `cweagans/composer-patches`). Se um update fizer um patch deixar de aplicar, o `composer install` falha; ajuste o patch no mesmo branch.

## Nova chamada ao TMDB

**Branch:** a da funcionalidade que precisa da chamada.

1. **Declare o método na porta** `src/Application/Shared/Gateway/MovieDatabaseGatewayInterface.php`, no padrão dos vizinhos: devolve `array<string, mixed>`, e recebe `?string $language = null` se o conteúdo tem idioma (e `int $page = 1`, se for lista).
2. **Implemente no `TmdbApiService`** com `requestJson($caminho, $query, $recurso, $id)`. Passe recurso e id quando for um recurso único: é o que transforma o 404 do TMDB em 404 da API. Parâmetros `null` não vão para a query.
3. **Teste sem rede** em `TmdbApiServiceTest` (com `MockHttpClient`): o caminho e a query enviados, e o 404.
4. **Use a porta** no caso de uso, nunca o `TmdbApiService` direto.

Detalhes em [Como Criar um Endpoint](Como-Criar-um-Endpoint#2-se-precisar-de-dado-novo-do-tmdb-a-porta) e [Filmes e Pessoas](Filmes-e-Pessoas).

## Nova variável de ambiente ou segredo

**Branch:** a da funcionalidade que precisa dela.

1. **Decida o tipo:**
   - é **segredo** (senha, token, chave)? Vai para o **cofre**;
   - é **configuração** (URL, nome, limite)? Vai para o **`.env`**, com um valor padrão.
2. **Use pela configuração**, nunca com `getenv()` no código:
   - num pacote: `'%env(NOME)%'`, em `config/packages/*.yaml`;
   - num serviço: argumento `$nome: '%env(NOME)%'`, em `config/services.yaml`.
3. **Configuração:**
   - acrescente `NOME=valor-padrão` ao `.env`, com um comentário;
   - se os testes precisarem de outro valor, ao `.env.test`;
   - lembre que o Compose também lê o `.env` da raiz.
4. **Segredo:** grave nos cofres que precisam dele:
   ```bash
   docker compose exec app php bin/console secrets:set NOME                # dev
   docker compose exec app php bin/console secrets:set NOME --env=test     # se os testes precisam
   docker compose exec app php bin/console secrets:set NOME --env=prod     # produção (só grava; ler exige a chave)
   ```
5. **Produção:**
   - **Docker:** se o valor vem do servidor, acrescente `NOME: ${NOME:-}` ao `environment:` do `app` no `compose.prod.yaml` e, se for obrigatória, ao `check_env` do `docker/deploy-prod.sh`;
   - **Platform.sh:** crie a variável no projeto **antes** do merge que passa a usá-la. Se o build precisa dela, ela tem de ser visível no build.
6. **Rebuild:** o `.env` não é montado (`docker compose up --build -d`).
7. **Documente** na tabela de [Configuração e Segredos](Configuração-e-Segredos#as-variáveis).

## Nova migration

**Branch:** a da mudança de mapeamento. A migration vai **junto** com ela.

Passo a passo em [Banco de Dados](Banco-de-Dados#criar-uma-migration): mudar o XML, `doctrine:migrations:diff`, trazer o arquivo com `docker compose cp`, revisar, `migrate`, `schema:validate`, aplicar no stack de teste e rodar as suítes.

## Novo tipo de erro

**Branch:** a da funcionalidade que precisa dele (um tipo de erro novo muda o contrato da API).

Passo a passo em [Tratamento de Erros](Tratamento-de-Erros#como-criar-um-erro-novo):
- primeiro, veja se uma exceção existente com um construtor nomeado novo resolve;
- senão, crie uma classe em `src/Domain/Exception/` com o `getErrorType()`, o `action_required` (se houver) no `ExceptionListener`, a documentação nas EntryPoints e os testes.

## Nova regra de validação reaproveitável

**Branch:** a da funcionalidade.

Quando a mesma regra aparece em mais de um DTO, ela vira uma constraint `Compound`, como a `NewPassword`:

```php
#[Attribute(Attribute::TARGET_PROPERTY | Attribute::TARGET_METHOD)]
final class NewPassword extends Compound {
    protected function getConstraints(array $options): array {
        return [
            new Assert\NotBlank(message: 'Password cannot be blank'),
            new Assert\Length(min: 12, max: 4096, minMessage: '...', maxMessage: '...'),
            new Assert\PasswordStrength(),
            new Assert\NotCompromisedPassword(),
        ];
    }
}
```

- **Onde:** `src/Application/<Módulo>/Shared/Validation/` se for de um módulo só, e `src/Application/Shared/Validation/` se for de vários.
- **Uso:** `#[NewPassword]` na propriedade do Request DTO.
- **Swagger:** confira que ele mostra as mesmas regras; se for parâmetro de caminho ou de query, crie a constante em `ParameterSchema`.
- **Teste** os limites da regra.

## Mudar o texto de um email

**Branch:** `feature/…` (texto novo) ou `hotfix/…` (link quebrado em produção).

| Email | Template | Quem envia |
|---|---|---|
| confirmação de cadastro | `templates/registration/confirmation_email.html.twig` | `EmailVerifier` |
| reenvio da confirmação | `templates/registration/resend_confirmation_email.html.twig` | `EmailVerifier` |
| troca de senha | `templates/reset_password/email.html.twig` | `PasswordResetManager` |

- **Assunto:** está no `subject(...)` do adaptador, passando pelo tradutor.
- **Remetente:** `app.mailer.sender_address` e `app.mailer.sender_name`, em `config/services.yaml`.
- **Conferir:** dispare o fluxo em dev e veja o email no Mailpit (<http://localhost:8025>).
- **Testes:** `twig.strict_variables` está ligado. Uma variável inexistente no template quebra os testes de cadastro e de troca de senha.

## Traduzir as mensagens da API

**Branch:** `feature/translations-<idioma>`.

Toda mensagem já passa por `trans('Frase em inglês')`, e o idioma vem do prefixo da rota (`/pt_BR/api/...`). Só faltam os catálogos (veja [Decisões e Pendências](Decisões-e-Pendências)).

1. **Crie** `translations/messages.pt_BR.yaml`, com a frase em inglês como chave:
   ```yaml
   'Email cannot be blank': 'O email não pode ficar em branco'
   'Popular movies retrieved successfully': 'Filmes populares obtidos com sucesso'
   ```
2. **Veja as chaves que faltam:** `docker compose exec app php bin/console debug:translation pt_BR --only-missing`.
3. **`cache:clear`**, e confira chamando uma rota com `/pt_BR/`.
4. **Faça o mesmo para `es`.** O `en` não precisa de catálogo: a chave já é o texto.

`translations/` é montada no contêiner. O componente de tradução tem um patch para chaves aninhadas separadas por **espaço** (o mesmo separador do front); veja [Convenções de Código](Convenções-de-Código#mensagens-e-traduções).

## Novo tamanho de imagem

**Branch:** `feature/…`.

1. **Acrescente o tamanho** em `src/Application/Image/Shared/ImageSize.php`, nas **três** listas:
   - `BY_TYPE`, no tipo certo;
   - `ALL`;
   - `ROUTE_REQUIREMENT`.
2. **Rode o `ImageSizeTest`**, que garante que as três batem.
3. **Confira** o `GET /images/sizes` e o Swagger: o `enum` do `{size}` vem do `ImageSize`.

## Atualizar o submódulo do front ou da wiki

**Branch:** `git flow feature start update-front` (ou `update-wiki`), **no backend**.

```bash
git submodule update --remote assets/react      # o develop do front
git submodule update --remote StreamVibe.wiki   # o master da wiki
git add assets/react StreamVibe.wiki
git commit -m "chore: 🤖 update the front and wiki submodules"
```

Pull request para o `develop`, como qualquer feature. Mudanças **dentro** do front ou da wiki seguem o Gitflow **de cada um** (veja [Git e Contribuição](Git-e-Contribuição#submódulos-front-e-wiki)).

## Dar `ROLE_ADMIN` a alguém

**Branch:** nenhum. É dado, não código.

```bash
docker compose exec app php bin/console dbal:run-sql "UPDATE \"user\" SET roles = '[\"ROLE_ADMIN\"]' WHERE email = 'pessoa@example.com'"
```

A pessoa precisa fazer login de novo: os papéis vão dentro do JWT. Em produção, rode o mesmo SQL pelo caminho da receita abaixo. Veja [Autenticação e Segurança](Autenticação-e-Segurança#papéis).

## Rodar um comando do Symfony em produção

**Branch:** nenhum, se o comando só **lê** ou mexe em **dados**. Se a correção exige mudar código, é um hotfix.

| Onde | Como |
|---|---|
| Platform.sh | `platform ssh -e master` e, lá dentro, `php bin/console <comando>` |
| Docker (`compose.prod.yaml`) | `docker compose -f compose.prod.yaml exec app php bin/console <comando>` |

Antes de qualquer comando que **escreve** (`dbal:run-sql` com `UPDATE` ou `DELETE`, `doctrine:migrations:execute`…), faça backup: `bash docker/deploy-prod.sh backup` no Docker, ou o backup do Platform.sh. Combine com a equipe.

## Publicar uma versão

**Branch:** `git flow release start <x.y.z>`, a partir do `develop`.

Passo a passo e checklist em [Git e Contribuição](Git-e-Contribuição#release-do-develop-para-produção) e [CI/CD e Deploy](CI-CD-e-Deploy#antes-de-publicar-uma-versão). Em resumo:
1. só ajustes de release no branch;
2. `git flow release finish -m "Release x.y.z" x.y.z`;
3. `git push origin master develop --tags`.

## Corrigir produção às pressas

**Branch:** `git flow hotfix start <x.y.z>`, a partir do `master`. Mesmo com pressa, **nunca** um commit direto no `master`.

1. Corrija e escreva o teste que pegaria o bug.
2. Rode as suítes, uma de cada vez.
3. `git flow hotfix finish -m "Hotfix x.y.z" x.y.z`. A correção vai para o `master` **e** para o `develop`.
4. `git push origin master develop --tags`. O deploy de produção é automático.
5. Confira o `/health` de produção e registre no [Histórico de Mudanças](Histórico-de-Mudanças).
