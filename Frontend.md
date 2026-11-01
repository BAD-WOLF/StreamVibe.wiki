O frontend é uma SPA em React que consome esta API. Ele vive num **repositório próprio**, [`BAD-WOLF/react-front-streamvibe`](https://github.com/BAD-WOLF/react-front-streamvibe), que o backend inclui como submódulo em `assets/react`. Esta página explica como rodá-lo, como ele fala com a API e o que hoje está **desalinhado** entre os dois.

> [!IMPORTANT]
> 🔀 **Gitflow:** o front tem o **próprio** Gitflow, com `develop`, `master`, `feature/*`… (o histórico dele mostra, por exemplo, "Merge pull request #11 from BAD-WOLF/feature/home"). Mudança no front é feita **no repositório do front**, num branch de lá, e entra no `develop` dele por pull request. O backend só guarda um ponteiro para um commit do front; atualizar esse ponteiro é um commit no backend, num branch `feature/` do backend (veja [Git e Contribuição](Git-e-Contribuição#submódulos-front-e-wiki)).

## A stack

| Peça | Versão (`package.json`) |
|---|---|
| React / React DOM | 19 |
| TypeScript | 5.8 |
| Vite | 7.1 |
| Tailwind CSS | 4 |
| react-router-dom | 7 |
| i18next / react-i18next | 25 / 15 |
| motion, lucide-react, react-icons | animações e ícones |
| gerenciador de pacotes | **Yarn** (`yarn.lock`, formato v1) |

## Rodar

**Com Docker** (o jeito do projeto), dentro do submódulo:

```bash
cd assets/react
docker compose up --build -d    # http://localhost:5173
```

- O `compose.yaml` + `compose.override.yaml` do front usam o estágio `base` do `docker/Dockerfile` (Node 20) e rodam `yarn dev --host 0.0.0.0`, o Vite em modo dev.
- O override **não monta o código**: ele entra na imagem no build, então uma mudança no código pede `docker compose up --build -d`. O `.devcontainer` do front (VS Code, WebStorm) roda o editor dentro do contêiner.
- Só o `compose.yaml` (`docker compose -f compose.yaml up --build -d`) sobe o estágio `prod`: o `yarn build` servido por `npx serve` na mesma porta.

**Sem Docker:** Node 20 ou mais e Yarn; `yarn install` e `yarn dev`.

**Scripts:** `yarn dev`, `yarn build` (`tsc -b` e `vite build`), `yarn lint`, `yarn preview` e `yarn i18n:extract`.

### Variáveis

| Arquivo | `VITE_BACKEND_API_DOMAIN` |
|---|---|
| `.env.development` | `http://localhost:8000` (a API do dev do backend) |
| `.env.production` | `http://api-streamvibe.duckdns.org:8000` |

O `vite.config.ts` também libera o host `ui-streamvibe.duckdns.org` no servidor de dev.

**CORS:** a API aceita origens que casam com `CORS_ALLOW_ORIGIN`: `localhost`, `127.0.0.1` e `ui-streamvibe.duckdns.org`, em qualquer porta (veja [Configuração e Segredos](Configuração-e-Segredos)). Front em outro domínio precisa entrar nessa regex.

## Estrutura

```
src/
├── app/                 App.tsx (espera o i18n e monta as rotas) · AppRoutes.tsx
├── features/
│   ├── auth/
│   │   ├── login-register/   components · hooks · pages · services · types · utils
│   │   └── repassword/       components · hooks · pages · services · types · utils
│   ├── Content/              home/ (components, pages) · services · utils · components
│   └── layout/               Header · Footer
├── i18n/i18n.ts         carrega os catálogos de translations/ (chave separada por espaço)
└── shared/              components · styles (globals.scss, tailwind.css, estilos em TS) · types
```

- **Mesma ideia do backend:** cada funcionalidade com as mesmas pastas (`components`, `hooks`, `pages`, `services`, `types`, `utils`).
- **Aliases do Vite:** `@app`, `@i18n`, `@auth`, `@content`, `@layout` e `@shared`.
- **Tipos da API** ficam em `src/shared/types/auth/`, separados em `payloads/` (o que o front envia) e `responses/` (o que recebe).

**Rotas** (`AppRoutes.tsx`), todas com o idioma opcional na frente:

| Rota | Página |
|---|---|
| `/:_locale?/home` | Home (destaques e categorias) |
| `/:_locale?/auth` | login e cadastro |
| `/:_locale?/auth/repassword/:token?` | pedir o link e definir a senha nova. O link do email da API cai aqui: `{FRONTEND_UI_DOMAIN}/auth/repassword/{token}` |

**Idiomas:** o front usa i18next com `keySeparator: ' '` (chave separada por **espaço**). É o mesmo separador que o backend usa, graças ao patch do componente de tradução (veja [Convenções de Código](Convenções-de-Código#mensagens-e-traduções)). Os catálogos sairiam em `translations/` pelo `yarn i18n:extract`, mas ainda não há nenhum versionado; sem eles, a tela mostra a própria chave.

## Como o front fala com a API

| O quê | Como |
|---|---|
| endereço | `VITE_BACKEND_API_DOMAIN` + `/{locale}/api/...`; o locale vem do parâmetro `_locale` da rota, com `pt_BR` como padrão |
| login | `POST {API}/api/login_check` com `{email, password}` |
| tokens | `token` e `refresh_token` guardados no `localStorage` |
| renovação | `refreshTokenService` chama `POST /{locale}/api/token/refresh`, mas nada o usa ainda |
| rotas protegidas | nenhuma chamada manda `Authorization: Bearer` ainda: a lista de filmes da Home é fixa no código |

## O que está desalinhado hoje

O backend mudou bastante na revisão de out/2026 (veja [Histórico de Mudanças](Histórico-de-Mudanças)), e o front ainda não acompanhou. Estes são os ajustes, todos do lado do front:

| Onde, no front | O front faz | A API espera ou devolve | Efeito hoje |
|---|---|---|---|
| `registerService` e o tipo `RegisterPayload` | envia `{email, password}` | exige também `agreeTerms: true` | **todo cadastro pelo front dá 400** ("You must agree to the terms and conditions"). O formulário precisa do aceite |
| `validateAuth.ts` e `validateRepassword.ts` | senha com pelo menos 8 caracteres | pelo menos 12, força média e fora de vazamentos conhecidos | o front aceita senhas que a API recusa |
| leitura de erro, em todos os services | `errorData.message` | `error.message`, com detalhes em `error.errors`; só os 401 do JWT usam `message` no nível de cima | o usuário vê uma mensagem genérica no lugar do motivo real |
| `requestPasswordReset` | `POST /{locale}/api/reset-password/request` | `POST /{locale}/api/reset-password` | 404 |
| `validateResetToken` | `GET /{locale}/api/reset-password/validate/{token}` | `GET /{locale}/api/reset-password/status/{token}` (400 inválido, 410 vencido) | 404 |
| `resetPassword` | `POST /{locale}/api/reset-password/reset` com `{token, plainPassword}` | `POST /{locale}/api/reset-password/confirm` com `{token, password}` | 404 |
| tipos de resposta (`RegisterResponse`, `Repassword*Response`) | `{message}`, `{success, result: {status}}`, `{status}` | o envelope `{success, data, message}`, com os campos de cada rota em `data` (veja a [Referência da API](Referência-da-API)) | o front confere `resp.success` e nunca lê os dados |
| `Repassword.tsx` | lê o parâmetro de rota `locale` | a rota se chama `_locale` (como no `Auth.tsx`) | a troca de senha sempre usa `pt_BR` |
| `movieList.service.ts` e o tipo `Movie` | lista fixa, com imagens do Unsplash; `{title, description, poster_path, videoUrl}` | `GET /{locale}/api/movies/popular` e as outras listas, com JWT; o item tem `title`, `overview`, `poster_url`… | a Home não mostra dados reais |
| chamadas autenticadas | o token fica guardado, mas não é enviado | catálogo e imagens exigem `Authorization: Bearer` | — (falta um cliente HTTP que mande o token e renove com o refresh) |

Há ainda um ponto do lado do backend: o link de confirmação de email abre a **API**, não uma página do front (veja [Cadastro e Verificação de Email](Cadastro-e-Verificação-de-Email#o-link-de-confirmação)).

> [!IMPORTANT]
> 🔀 **Gitflow:** quando uma mudança mexe no contrato da API, o backend e o front andam juntos. É uma feature em cada repositório, com o mesmo nome (por exemplo `feature/register-agree-terms` nos dois), e os dois chegam a `master` no mesmo release. Depois, atualize o ponteiro do submódulo no backend.
