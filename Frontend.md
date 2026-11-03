O frontend é uma SPA em React que consome esta API. Ele vive num **repositório próprio**, [`BAD-WOLF/react-front-streamvibe`](https://github.com/BAD-WOLF/react-front-streamvibe), que o backend inclui como submódulo em `assets/react`, e tem **a própria wiki**: [wiki do front](https://github.com/BAD-WOLF/react-front-streamvibe/wiki), com a arquitetura, cada tela e o guia de desenvolvimento. Esta página resume o front do ponto de vista da API: como rodá-lo junto com o backend, como ele fala com a API e o que ainda depende do backend.

> [!IMPORTANT]
> 🔀 **Gitflow:** o front tem o **próprio** Gitflow, com `develop`, `master`, `feature/*`… (o histórico dele mostra, por exemplo, "Merge pull request #11 from BAD-WOLF/feature/home"). Mudança no front é feita **no repositório do front**, num branch de lá, e entra no `develop` dele por pull request. O backend só guarda um ponteiro para um commit do front; atualizar esse ponteiro é um commit no backend, num branch `feature/` do backend (veja [Git e Contribuição](Git-e-Contribuição#submódulos-front-e-wiki)).

## A stack

| Peça | Versão (`package.json`) |
|---|---|
| React / React DOM | 19 |
| TypeScript | 5.8, no modo mais estrito (o ESLint cobra um tipo em tudo) |
| Vite | 7.1 |
| Tailwind CSS | 4 |
| react-router-dom | 7 |
| i18next / react-i18next | 25 / 15 |
| motion, lucide-react, react-icons | animações e ícones |
| Node / gerenciador de pacotes | Node 22 e **Yarn** (`yarn.lock`, formato v1) |

## Rodar

**Com Docker** (o jeito do projeto), dentro do submódulo:

```bash
cd assets/react
docker compose up --build -V    # http://localhost:5173
```

- O `compose.yaml` + `compose.override.yaml` do front usam o estágio `base` do `docker/Dockerfile` (Node 22) e rodam `yarn dev --host 0.0.0.0`, o Vite em modo dev.
- O código é montado no contêiner, e cada alteração aparece na hora. O polling (`CHOKIDAR_USEPOLLING`) faz isso funcionar também no WSL2 com o código em `/mnt/c`. Depois de mudar dependências, o `-V` recria o volume do `node_modules`.
- Só o `compose.yaml` (`docker compose -f compose.yaml up --build -d`) sobe o estágio `prod`: o `yarn build` servido pelo `serve` (versão fixa, instalado na imagem) na mesma porta.

**Sem Docker:** Node 22 e Yarn 1; `yarn install --frozen-lockfile` e `yarn dev`.

**Scripts:** `yarn dev`, `yarn build` (`tsc -b` e `vite build`), `yarn typecheck`, `yarn lint` (falha com qualquer aviso), `yarn verify` (os dois anteriores), `yarn preview` e `yarn i18n:extract`. O workflow **Check** do front roda o lint e o build em todo PR.

### Variáveis

| Arquivo | `VITE_BACKEND_API_DOMAIN` |
|---|---|
| `.env.development` | `http://localhost:8000` (a API do dev do backend) |
| `.env.production` | `http://api-streamvibe.duckdns.org:8000` |

O `vite.config.ts` também libera o host `ui-streamvibe.duckdns.org` no servidor de dev.

**CORS:** a API aceita origens que casam com `CORS_ALLOW_ORIGIN`: `localhost`, `127.0.0.1` e `ui-streamvibe.duckdns.org`, em qualquer porta (veja [Configuração e Segredos](Configuração-e-Segredos)). Front em outro domínio precisa entrar nessa regex.

## Como o front fala com a API

| O quê | Como |
|---|---|
| endereço | `VITE_BACKEND_API_DOMAIN` + `/{locale}/api/...`. O locale é o primeiro segmento da URL do front (`/pt_BR/home`), e o `language` do TMDB sai dele (`pt-BR`) |
| envelope | o `httpClient` abre o `{success, data, message}` num lugar só; os services devolvem `{data, message}` |
| erros | `{success: false, error}` vira um `ApiError` (`type`, `message`, `errors`, `action_required`), e a tela mostra a mensagem da API como ela veio |
| login | `POST {API}/api/login_check` com `{email, password}` |
| tokens | `token` e `refresh_token` no `localStorage` |
| rotas 🔒 | `Authorization: Bearer`. O JWT é renovado antes de vencer e depois de um 401 (`POST /{locale}/api/token/refresh`), uma renovação por vez; um refresh recusado encerra a sessão |
| links dos emails | `{FRONTEND_UI_DOMAIN}/auth/repassword/{token}` cai na troca de senha (o front põe o idioma na frente). A página de confirmação de email também existe, em `/{locale}/auth/verify-email`, mas o email ainda não aponta para ela |

**Idiomas:** o front usa i18next com `keySeparator: ' '` (chave separada por **espaço**), o mesmo separador que o backend usa, graças ao patch do componente de tradução (veja [Convenções de Código](Convenções-de-Código#mensagens-e-traduções)). Os catálogos do front (`translations/messages.{en,pt_BR,es}.json`) estão versionados e saem do `yarn i18n:extract`.

## O que o front usa da API

Todas as rotas: as 31 do Swagger, o refresh do JWT e o `GET /health`.

| Tela do front | Endereço | Rotas da API |
|---|---|---|
| Login e cadastro | `/:locale/auth` | `login_check`, `register` (com `agreeTerms`), `resend-verification`, `verify/email/status/{userId}` (espera a confirmação sozinha) |
| Confirmação de email | `/:locale/auth/verify-email?expires&id&signature&token` | `verify/email/validate`, `verify/email` |
| Troca de senha | `/:locale/auth/repassword/:token?` | `reset-password`, `reset-password/status/{token}`, `reset-password/confirm`, `reset-password/cancel` |
| Minha conta | `/:locale/account` | `reset-password` (o próprio email), `reset-password/requests/{userId}`, `verify/email/status/{userId}` (admin) |
| Home | `/:locale/home` | `movies/trending/{day,week}`, `movies/popular`, `movies/top-rated`, `movies/now-playing`, `movies/{id}/videos` |
| Listas e busca | `/:locale/movies/list/:list`, `/:locale/movies/search?q=` | as quatro listas, paginadas; `movies/search/{query}/{page}` com `year`, `primary_release_year`, `region` e `include_adult` |
| Filme | `/:locale/movies/:id` | detalhes, créditos, vídeos, imagens, similares e recomendações |
| Pessoa | `/:locale/person/:id` | detalhes, ids externos, imagens, créditos em filmes e em séries |
| Visualizador de imagens | galerias do filme e da pessoa | `images/sizes`, `images/info/{endpoint}`, `image/{size}/{endpoint}`, `image/{endpoint}` |
| Rodapé | as telas com login | `GET /health` |

A tela de cada uma está na página [Features](https://github.com/BAD-WOLF/react-front-streamvibe/wiki/3%29-Features) da wiki do front.

## O que ainda depende do backend

| Pendência | Efeito no front | O que resolve |
|---|---|---|
| o JWT não traz o id da conta | o `reset-password/requests/{userId}` pede o id; o front usa o `user_id` que o cadastro devolveu naquele navegador | o `id` no payload do JWT (um listener de `JWTCreatedEvent`) ou um `GET /me` |
| o CORS não expõe o `Retry-After` (`expose_headers` só tem `Link`) | depois de um 429, o front não sabe quanto esperar | acrescentar `Retry-After` ao `expose_headers` |
| o link de confirmação de email abre a **API** | quem clica vê um JSON (veja [Cadastro e Verificação de Email](Cadastro-e-Verificação-de-Email#o-link-de-confirmação)) | apontar o link para `{FRONTEND_UI_DOMAIN}/{locale}/auth/verify-email?expires&id&signature&token` |
| não há catálogos de tradução no backend | as mensagens de erro chegam em inglês, mesmo com a tela em português | criar os catálogos (veja [Receitas](Receitas#traduzir-as-mensagens-da-api)); o front já manda o idioma no prefixo |
| não há rotas de gêneros, discover e detalhes de série | a Home não tem linhas por gênero, e os créditos de TV não têm link | quando o produto pedir |

As mesmas pendências estão em [Decisões e Pendências](Decisões-e-Pendências#frontend).

> [!IMPORTANT]
> 🔀 **Gitflow:** quando uma mudança mexe no contrato da API, o backend e o front andam juntos. É uma feature em cada repositório, com o mesmo nome (por exemplo `feature/register-agree-terms` nos dois), e os dois chegam a `master` no mesmo release. Depois, atualize o ponteiro do submódulo no backend.
