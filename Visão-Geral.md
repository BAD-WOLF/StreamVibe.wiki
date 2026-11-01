## O que é

O **StreamVibe** é uma plataforma de streaming de filmes e séries. Hoje o backend entrega:

- **Conta:**
  - cadastro com confirmação por email;
  - login com JWT e renovação por refresh token;
  - troca de senha por link no email.
- **Catálogo:** filmes e pessoas (elenco e equipe) vindos do [TMDB](https://www.themoviedb.org/), com busca, listas (populares, em cartaz, tendência…), detalhes, créditos, imagens, vídeos e recomendações.
- **Imagens:** um proxy para as imagens do CDN do TMDB, com escolha de tamanho e de formato.

O catálogo **não fica no nosso banco**: cada requisição de filme ou pessoa consulta o TMDB na hora. O banco próprio guarda só o que é nosso: contas, refresh tokens e pedidos de troca de senha.

## As peças e como se ligam

```mermaid
flowchart LR
    U([Pessoa usuária]) --> F["Frontend<br/>React + TypeScript + Vite<br/>porta 5173"]
    F -- "HTTP/JSON<br/>Authorization: Bearer JWT" --> B["Backend (este repositório)<br/>PHP 8.4 + Symfony + API Platform<br/>porta 8000"]
    B -- "HTTPS + TMDB_TOKEN" --> T[("TMDB API<br/>filmes, pessoas, imagens")]
    B --> P[("PostgreSQL 16<br/>contas, refresh tokens,<br/>pedidos de troca de senha")]
    B -- SMTP --> M["Mailer<br/>Mailpit em dev"]
    B -. erros .-> S["Sentry"]
    M -. "link de confirmação<br/>(abre a API)" .-> U
    M -. "link de troca de senha<br/>(abre o front)" .-> U
```

## Os três repositórios

| Repositório | O que é | Onde aparece no backend |
|---|---|---|
| [`BAD-WOLF/StreamVibe`](https://github.com/BAD-WOLF/StreamVibe) | **Backend**: a API. É o assunto principal desta wiki. | é a raiz |
| [`BAD-WOLF/react-front-streamvibe`](https://github.com/BAD-WOLF/react-front-streamvibe) | **Frontend**: SPA em React, com repositório e Docker próprios | submódulo em `assets/react` |
| [`BAD-WOLF/StreamVibe.wiki`](https://github.com/BAD-WOLF/StreamVibe/wiki) | **Esta wiki** | submódulo em `StreamVibe.wiki` |

O backend referencia os outros dois como **submódulos git**. Clonar com `--recurse-submodules` traz tudo junto (veja [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento)).

## Stack do backend

Versões travadas no `composer.lock`:

| Peça | Versão | Para quê |
|---|---|---|
| PHP | 8.4 | linguagem (property hooks, `private(set)` e `new` sem parênteses são usados no código) |
| Symfony | componentes 7.4 e 8.x (`framework-bundle` 8.0.15, `security-bundle` 7.4.15) | framework |
| API Platform | 4.3.17 | rotas e documentação OpenAPI/Swagger (os controllers são nossos; veja [Arquitetura](Arquitetura)) |
| Doctrine ORM / DBAL | 3.6.8 / 4.4.4 | persistência; mapeamento em XML |
| PostgreSQL | 16 | banco |
| LexikJWTAuthenticationBundle | 3.2.0 | login e JWT |
| GesdinetJWTRefreshTokenBundle | 1.5.1 | refresh token |
| SymfonyCasts ResetPassword / VerifyEmail | 1.25.0 / 1.18.0 | tokens de troca de senha e links assinados de confirmação |
| Symfony HttpClient | 8.1.4 | chamadas ao TMDB |
| Symfony Mailer + Twig | 8.1.2 / 3.28 | emails (templates em `templates/`) |
| NelmioCorsBundle | 2.6.1 | CORS para o front |
| Sentry | 5.12.0 | monitoramento de erros (dev e prod) |
| PHPUnit + DAMA DoctrineTestBundle | 12.5.33 / 8.6.0 | testes (cada teste roda numa transação desfeita no fim) |
| GD | extensão PHP | recompressão de imagens JPEG |

O frontend usa React 19, TypeScript 5.8, Vite 7, Tailwind 4, react-router 7 e i18next, com Yarn. Veja [Frontend](Frontend).

## Ambientes

| Ambiente | Onde roda | Como sobe |
|---|---|---|
| **dev** | sua máquina, Docker | `docker compose up --build -d` |
| **test** | sua máquina, Docker, isolado do dev | `docker compose -f compose.test.yaml up --build -d --wait` |
| **CI** | GitHub Actions, a cada push e PR | automático (`.github/workflows/symfony.yml`) |
| **prod** | Platform.sh (branches `develop` e `master`) | automático (`.github/workflows/deploy.yaml`) |
| **prod alternativo** | qualquer servidor com Docker | `docker/deploy-prod.sh deploy` (`compose.prod.yaml`) |

Detalhes em [Docker e Ambientes](Docker-e-Ambientes) e [CI/CD e Deploy](CI-CD-e-Deploy).

> [!IMPORTANT]
> 🔀 **Gitflow:** repare na última coluna. O deploy é **automático por branch**: push no `develop` publica no ambiente develop, e push no `master`, em produção. É por isso que o projeto segue o Gitflow à risca e que esses dois branches nunca recebem commit direto (veja [Git e Contribuição](Git-e-Contribuição)).

## Idiomas

Há dois "idiomas" diferentes, e é fácil confundir:

- **Prefixo da rota** (`/en/api/...`, `/pt_BR/api/...`, `/es/api/...`): o idioma das **mensagens da API** e dos emails. É obrigatório; outro valor dá 404. Hoje ainda não há catálogos de tradução, então as mensagens saem em inglês (veja [Decisões e Pendências](Decisões-e-Pendências)).
- **`?language=`** nas rotas de filmes e pessoas (`pt-BR`, `en-US`…): o idioma do **conteúdo do TMDB**, como títulos e sinopses. É opcional; sem ele o TMDB responde em inglês.

## O que ainda não existe

Para ninguém procurar o que não está lá:
- player ou streaming de vídeo;
- catálogo próprio;
- listas e favoritos;
- painel de administração;
- endpoints de séries (do TMDB, só os créditos de TV de uma pessoa);
- catálogos de tradução.

O que está planejado ou em discussão fica em [Decisões e Pendências](Decisões-e-Pendências).
