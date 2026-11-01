A cola dos comandos. Rode tudo na raiz do projeto. `exec app` executa dentro do contêiner da API de dev.

> [!TIP]
> Para não digitar tanto, crie um alias: `alias sv='docker compose exec app php bin/console'`. Assim, `sv cache:clear`.

## Ambiente de dev

| Para | Comando |
|---|---|
| subir (e reconstruir se precisar) | `docker compose up --build -d` |
| parar | `docker compose down` |
| ver os contêineres | `docker compose ps` |
| logs da API, ao vivo | `docker compose logs -f app` |
| abrir um terminal no contêiner | `docker compose exec app bash` |
| abrir o PostgreSQL | `docker compose exec database psql -U app -d app` |
| testar se a API está viva | `curl http://localhost:8000/health` |
| ver os emails enviados | <http://localhost:8025> (Mailpit) |
| Swagger | <http://localhost:8000/pt_BR/api/docs> |

O `docker/deploy-dev.sh` reúne vários destes comandos (`up`, `down`, `logs-app`, `shell`, `db-shell`, `status`, `health`, `migrate`, `cache-clear`, `test`…). Rode `bash docker/deploy-dev.sh help` para ver a lista.

## Console do Symfony

Todos estes rodam com `docker compose exec app php bin/console <comando>`:

| Para | Comando |
|---|---|
| limpar o cache | `cache:clear` |
| listar as rotas | `debug:router` (uma só: `debug:router post_register`) |
| ver os mapeamentos DTO → Output registrados | `debug:container --tag=app.output_mapper` |
| conferir o container (serviços, argumentos) | `lint:container` |
| validar YAML e Twig | `lint:yaml config` · `lint:twig templates` |
| exportar o OpenAPI | `api:openapi:export --output=var/openapi.json` |
| criar uma migration a partir do mapeamento | `doctrine:migrations:diff` |
| aplicar as migrations | `doctrine:migrations:migrate -n` |
| status das migrations | `doctrine:migrations:status` |
| conferir mapeamento × banco | `doctrine:schema:validate` |
| rodar um SQL | `dbal:run-sql "SELECT id, email, is_verified FROM \"user\""` |
| gerar as chaves JWT se faltarem | `lexik:jwt:generate-keypair --skip-if-exists` |
| conferir as chaves JWT | `lexik:jwt:check-config` |
| listar os segredos do cofre de dev | `secrets:list --reveal` (não cole os valores em lugar nenhum) |
| gravar um segredo | `secrets:set NOME_DO_SEGREDO` (`--env=prod` para produção) |
| ver as variáveis carregadas dos `.env` | `dotenv:show` (filtro: `dotenv:show TMDB`) |

Em **dev**, a rota `GET /test/mapping` mostra todos os mapeamentos do auto-mapping e um exemplo de JSON gerado. Em teste e prod ela não existe (404).

## Testes

Sempre **uma suíte de cada vez**. Detalhes em [Testes](Testes).

| Para | Comando |
|---|---|
| subir o stack de teste | `docker compose -f compose.test.yaml up --build -d --wait` |
| rodar tudo, suíte por suíte | `./run-tests.sh all` |
| uma suíte pelo script | `./run-tests.sh unit` · `./run-tests.sh integration` · `./run-tests.sh api` |
| opções do script | `-s` para no primeiro erro · `-v` mostra um teste por linha (testdox) · `-c` gera cobertura |
| uma suíte direto | `docker compose -f compose.test.yaml exec app vendor/bin/phpunit --testsuite=Unit` |
| um arquivo | `docker compose -f compose.test.yaml exec app vendor/bin/phpunit tests/Application/Api/Movie/MovieApiTest.php` |
| um teste pelo nome | `docker compose -f compose.test.yaml exec app vendor/bin/phpunit --testsuite=Application --filter testUnknownMovieIsA404` |
| parar o stack de teste | `docker compose -f compose.test.yaml down` |

## Dependências (Composer)

Só `src/`, `config/`, `templates/` e `translations/` são montados no contêiner. O `composer.json` e o `composer.lock` **não**: são copiados para a imagem no build. Por isso, para adicionar ou atualizar um pacote, siga a receita [Adicionar ou atualizar uma dependência](Receitas#adicionar-ou-atualizar-uma-dependência). Em resumo:
1. `composer require` dentro do contêiner;
2. `docker compose cp` para trazer `composer.json`, `composer.lock` e `symfony.lock` de volta;
3. rebuild.

> [!IMPORTANT]
> 🔀 **Gitflow:** dependência nova ou atualizada é uma mudança como outra qualquer: num branch `feature/` (commit `chore: 🤖 …`), com os testes rodando e por pull request. E quem trouxer esse `develop` depois precisa de rebuild, porque o `composer.lock` não é montado no contêiner.

## Git (Gitflow)

| Para | Comando |
|---|---|
| configurar o Gitflow no clone (uma vez) | `git flow init -d` |
| começar uma funcionalidade | `git checkout develop && git pull origin develop && git flow feature start <nome>` |
| começar uma correção de algo que ainda não está em produção | `git flow bugfix start <nome>` (a partir do `develop` atualizado) |
| publicar o branch, para abrir o pull request para o `develop` | `git flow feature publish <nome>` |
| trazer o `develop` novo para o seu branch | `git checkout feature/<nome> && git merge develop` |
| trocar de feature / listar as features | `git flow feature checkout <nome>` · `git flow feature list` |
| apagar o branch depois do merge do PR | `git checkout develop && git pull origin develop && git flow feature delete <nome>` |
| preparar uma versão | `git flow release start <x.y.z>`, depois `git flow release finish -m "Release x.y.z" <x.y.z>` e `git push origin master develop --tags` |
| corrigir algo em produção | `git flow hotfix start <x.y.z>`, depois `git flow hotfix finish -m "Hotfix x.y.z" <x.y.z>` e `git push origin master develop --tags` |
| devolver os submódulos ao commit gravado no backend | `git submodule update --init --recursive` |
| apontar o front para o `develop` mais novo dele | `git submodule update --remote assets/react` (num branch `feature/`; é um commit no backend) |

> [!IMPORTANT]
> 🔀 **Gitflow:** não existe "só um commitzinho" no `develop` ou no `master`. Push neles publica (deploy automático no Platform.sh). Feature e bugfix entram por pull request; release e hotfix, pelo `finish` com tag. Detalhes, convenção de commit e o que fazer quando algo dá errado: [Git e Contribuição](Git-e-Contribuição).
