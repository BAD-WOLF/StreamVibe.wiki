O projeto segue o **Gitflow**, sem exceção. Organização é um dos pontos fortes do StreamVibe: todo mundo trabalha do mesmo jeito, então ninguém se perde, e o histórico conta a história do projeto. Um único atalho, como um commit direto no `develop` ou um branch com nome inventado, quebra o ritmo da equipe inteira.

E aqui há um motivo a mais: **push no `develop` ou no `master` publica.** Os dois disparam o deploy automático no Platform.sh (veja [CI/CD e Deploy](CI-CD-e-Deploy)).

> [!IMPORTANT]
> 🔀 **Gitflow:** ao longo da wiki você vai encontrar lembretes neste formato, nos pontos em que é fácil esquecer do fluxo (trocar um segredo, criar uma migration, atualizar um submódulo…). Toda mudança no repositório, por menor que seja, nasce num branch do Gitflow.

## Os branches

```mermaid
%%{init: {'gitGraph': {'mainBranchName': 'master'}}}%%
gitGraph
    commit id: "início"
    branch develop
    checkout develop
    commit id: "base"
    branch feature/movies-upcoming
    checkout feature/movies-upcoming
    commit id: "feat"
    commit id: "test"
    checkout develop
    merge feature/movies-upcoming id: "PR #60"
    branch release/1.0.0
    checkout release/1.0.0
    commit id: "versão"
    checkout master
    merge release/1.0.0 tag: "1.0.0"
    checkout develop
    merge release/1.0.0
    checkout master
    branch hotfix/1.0.1
    checkout hotfix/1.0.1
    commit id: "fix"
    checkout master
    merge hotfix/1.0.1 tag: "1.0.1"
    checkout develop
    merge hotfix/1.0.1
```

| Branch | Para quê | Sai de | Volta para | Como o código chega |
|---|---|---|---|---|
| `master` | **produção**. Cada push faz deploy | — | — | só pelo `finish` de `release` e de `hotfix` |
| `develop` | **integração**: o próximo release. Cada push faz deploy no ambiente `develop` | — | — | pelo PR de cada feature e bugfix, e pelo `finish` de release e de hotfix |
| `feature/<nome>` | funcionalidade nova, refatoração, documentação, dependência… | `develop` | `develop` | **pull request** |
| `bugfix/<nome>` | correção de algo que ainda não está em produção | `develop` | `develop` | **pull request** |
| `release/<x.y.z>` | preparar uma versão: número, changelog, últimos ajustes | `develop` | `master` **e** `develop`, com tag | `git flow release finish` |
| `hotfix/<x.y.z>` | correção urgente de algo que **já está em produção** | `master` | `master` **e** `develop`, com tag | `git flow hotfix finish` |
| `support/<nome>` | manter uma versão antiga | uma tag | — | (sem uso hoje) |

- **Nomes:** `<nome>` em inglês, minúsculo, com hífen: `feature/movies-upcoming`, `bugfix/reset-token-expiry`. Use exatamente os prefixos da tabela: `feat/`, `fix/` ou `hotfixes/` fogem do fluxo, e as ferramentas não os reconhecem.
- **Versões:** SemVer sem "v": `1.0.0`, `1.0.1`, `1.1.0` (a wiki já usou `0.1.0`). O backend ainda não tem release marcado; combine o primeiro número com a equipe.
- **Outros branches no GitHub:** `backup` e `monolito` existem no repositório, mas estão fora do fluxo. Nunca comece nada a partir deles.

## A ferramenta

Use o **git-flow (edição AVH)** na linha de comando ou um plugin da sua IDE. A ferramenta é escolha sua; **o fluxo não**.

| Sistema | Instalação |
|---|---|
| Ubuntu, Debian e **WSL** (o ambiente recomendado) | `sudo apt install git-flow` |
| macOS | `brew install git-flow-avh` |
| Windows | use pelo WSL, onde o projeto roda |

Nas IDEs da JetBrains (PhpStorm, WebStorm) há plugins de Git Flow no Marketplace (por exemplo, o *Git Flow Integration*). GitKraken e Sourcetree trazem o Git Flow embutido. Qualquer um serve, desde que use os mesmos nomes de branch do `git flow init` abaixo.

### Configurar, uma vez por clone

```bash
git checkout master && git checkout develop   # os dois precisam existir localmente
git flow init -d
git config --get-regexp gitflow               # confira
```

O `-d` aceita os padrões, que são os do projeto:

| Configuração | Valor |
|---|---|
| branch de produção | `master` |
| branch de desenvolvimento | `develop` |
| prefixos | `feature/`, `bugfix/`, `release/`, `hotfix/`, `support/` |
| prefixo das tags de versão | nenhum (a tag é `1.0.0`, não `v1.0.0`) |

O front (`assets/react`) e a wiki (`StreamVibe.wiki`) são **repositórios separados**, cada um com o seu Gitflow. Rode o `git flow init -d` dentro de cada um quando for trabalhar neles.

## O dia a dia: feature (e bugfix)

```bash
# 1. parta do develop atualizado
git checkout develop
git pull origin develop

# 2. abra o branch pelo git flow (bugfix: git flow bugfix start …)
git flow feature start movies-upcoming

# 3. trabalhe: código, testes, wiki; commits pequenos (formato abaixo)
git add -p
git commit

# 4. publique o branch
git flow feature publish movies-upcoming
```

5. **Abra o pull request no GitHub:** base `develop` ← `feature/movies-upcoming`. Título no formato do commit; descrição com o quê, o porquê e como testar.
6. **Espere o CI ficar verde e a revisão.** O CI roda no PR, não no push do branch: o filtro `"*"` do workflow não casa com nomes que têm `/`.
7. **Merge pelo GitHub**, com *merge commit*, como o histórico mostra ("Merge pull request #59 from BAD-WOLF/bugfix/…"). Esse merge faz deploy do ambiente `develop`.
8. **Limpe:**
   ```bash
   git checkout develop
   git pull origin develop
   git flow feature delete movies-upcoming          # apaga o branch local
   git push origin --delete feature/movies-upcoming # se o GitHub não apagou
   ```

**O develop andou enquanto você trabalhava?** Traga as mudanças para o seu branch com merge, como o histórico faz ("Merge branch 'develop' into feature/login"):

```bash
git checkout feature/movies-upcoming
git merge develop
```

Não faça rebase de branch já publicado: reescreve o histórico de quem baixou o branch.

> [!WARNING]
> **No backend e no front, não use `git flow feature finish` (nem `bugfix finish`).** Ele faz o merge no `develop` local e, no próximo push, publica sem CI e sem revisão. Ali, o "finish" de feature e bugfix é o merge do pull request. A exceção é a wiki, que não tem pull request (veja [A wiki também segue o fluxo](#a-wiki-também-segue-o-fluxo)).

## Release: do develop para produção

Quando o `develop` está pronto para virar versão:

```bash
git checkout develop && git pull origin develop
git flow release start 1.0.0
```

No branch de release, **só** ajustes de release:
- número da versão;
- [Histórico de Mudanças](Histórico-de-Mudanças) da versão;
- correções pequenas encontradas na conferência.

Nada de funcionalidade nova: ela espera o próximo release. Para quem quiser conferir antes, publique o branch com `git flow release publish 1.0.0`.

```bash
git flow release finish -m "Release 1.0.0" 1.0.0   # merge em master, tag 1.0.0 e merge de volta em develop
git push origin master develop --tags              # ← publica em produção
```

Confira o deploy na aba **Actions** do GitHub e depois o `GET /health` de produção.

## Hotfix: correção urgente em produção

```bash
git checkout master && git pull origin master
git flow hotfix start 1.0.1
# corrija, escreva o teste que pegaria o bug, rode as suítes
git flow hotfix finish -m "Hotfix 1.0.1" 1.0.1     # merge em master, tag e merge em develop
git push origin master develop --tags
```

Se houver um `release/*` aberto, a correção também precisa chegar a ele, senão o release fecha sem ela. Depois do `finish`, confira; se faltar, traga pela tag: `git checkout release/x.y.z && git merge 1.0.1`.

## Commits

O formato é o do **git-cz**: `tipo: emoji descrição`, em inglês, no imperativo e curto. Um escopo opcional vai entre parênteses: `refactor(api-docs): 💡 …`.

| Tipo | Emoji | Quando | Exemplo do histórico |
|---|---|---|---|
| `feat` | 🎸 | funcionalidade nova | `feat: 🎸 add JWT refresh token support` |
| `fix` | 🐛 | correção de bug | `fix: 🐛 ensure backend env variables are available by decrypting secrets first` |
| `refactor` | 💡 | mudança de código sem mudar comportamento | `refactor: 💡 migrate password reset flow to RESTful JSON API` |
| `chore` | 🤖 | build, Docker, dependências, ferramentas | `chore: 🤖 add tailwindcss` |
| `docs` | ✏️ | só documentação | `docs: ✏️ StreamVibe.wiki wiki submodule` |
| `style` | 💄 | formatação, sem mudar código | `style: 💄 corrige centralização da imagem` |
| `test` | 💍 | só testes | (ainda não usado; seria `test: 💍 cover the unknown locale routes`) |
| `perf` | ⚡️ | desempenho | `perf: ⚡️ Englobalization use namespaces` |
| `ci` | 🎡 | GitHub Actions, Dependabot | `ci: 🎡 add deploy workflow to Platform.sh for develop and master` |

- **Um commit, uma mudança lógica.** "fix X and refactor Y" são dois commits.
- **Mudou o contrato da API** (um campo, um status)? Diga no corpo do commit e no PR, e registre no [Histórico de Mudanças](Histórico-de-Mudanças).
- **Nunca** commite segredos: chaves, `.env.*.local`, tokens. O `.gitignore` cobre os conhecidos; o resto é atenção.

## Pull request: o checklist

- [ ] O branch é `feature/*` ou `bugfix/*` e a base do PR é `develop`.
- [ ] Os testes passam, **uma suíte de cada vez** (`./run-tests.sh all`; veja [Testes](Testes)).
- [ ] Endpoint novo ou alterado: teste de API, Swagger conferido e `OpenApiContractTest` verde.
- [ ] Os arquivos novos espelham os vizinhos (pasta, nome, docblock). Veja [Convenções de Código](Convenções-de-Código).
- [ ] Mudanças relevantes têm `NOTA (mês/ano)` explicando o porquê.
- [ ] A wiki foi atualizada no mesmo movimento (veja abaixo).
- [ ] Nada de segredo, arquivo de IDE ou lixo de build no diff.

Ao trocar código **fora** do Git (por mensagem, por pacote), mande sempre o **arquivo completo**, nunca um trecho (veja [Filosofia do Projeto](Filosofia-do-Projeto)).

## Submódulos: front e wiki

O backend guarda os outros dois repositórios como **submódulos**: um ponteiro para um commit de cada um. Três consequências:

1. **Atualizar o ponteiro é um commit no backend**, e portanto vai num branch do Gitflow do backend:
   ```bash
   git flow feature start update-front
   git submodule update --remote assets/react   # traz o develop do front (o branch padrão dele)
   git add assets/react
   git commit -m "chore: 🤖 update the front submodule"
   ```
   O mesmo vale para a wiki (`StreamVibe.wiki`, cujo branch padrão é o `master`).
2. **Dentro do submódulo você fica em "detached HEAD".** Para trabalhar no front, entre na pasta, vá para um branch (`cd assets/react && git checkout develop`) e siga o Gitflow **do front**.
3. **Hooks automáticos:** se você rodar `composer install` na sua máquina (fora do Docker), o `composer-git-hooks` instala hooks que rodam `git submodule update --init --recursive` depois de cada `checkout` e `merge`. Eles devolvem os submódulos ao commit gravado no backend.

## A wiki também segue o fluxo

- A wiki é o repositório `BAD-WOLF/StreamVibe.wiki`, com `master` e `develop`. **O GitHub só mostra o `master`.**
- **O GitHub não oferece pull request para wikis.** Por isso, aqui a feature fecha com o `finish` local, e a publicação é um release (ou um hotfix, para correção urgente). É o que o histórico da wiki mostra (`release/0.1.0`, `hotfix/image-center`):
  ```bash
  git flow feature start minha-mudanca
  # edite as páginas e confira o Markdown
  git flow feature finish minha-mudanca             # entra no develop da wiki
  git flow release start 0.2.0
  git flow release finish -m "Release 0.2.0" 0.2.0  # entra no master, que é o que o GitHub mostra
  git push origin master develop --tags
  ```
- **Mudança de documentação junto com mudança de código:** abra a feature na wiki com o mesmo nome da feature do código, e publique a wiki quando o código chegar ao ambiente correspondente.
- **Edição pela interface web** do GitHub cai direto no `master`. Use só para correções pequenas, e depois traga o `master` para o `develop` da wiki:
  ```bash
  git checkout develop && git merge master && git push origin develop
  ```
- **Imagens** ficam em `images/`, e os scripts que geram páginas e imagens, em `ferramentas/`: o mapa da infraestrutura (`ferramentas/gerar_mapa.py`; veja [Mapa da Infraestrutura](Mapa-da-Infraestrutura)) e a [Referência da API](Referência-da-API) (`ferramentas/gerar_referencia_api.py`).

## Nunca

- commit ou push direto no `develop` ou no `master`;
- `push --force` no `develop` ou no `master`;
- feature ou bugfix entrando no `develop` do backend ou do front sem pull request;
- release ou hotfix sem tag, ou o push sem `--tags`;
- branch com prefixo fora da tabela (`feat/`, `fix/`, `dev/`…);
- rebase de branch publicado;
- editar uma migration que já está no `develop` (crie outra; veja [Banco de Dados](Banco-de-Dados)).

## Deu errado?

| Situação | O que fazer |
|---|---|
| commitei no `develop` local e **não** dei push | `git branch feature/meu-trabalho` (guarda os commits), `git reset --hard origin/develop` (limpa o develop) e `git checkout feature/meu-trabalho` |
| commitei no `develop` e **dei push** | não reescreva nada. Avise a equipe e desfaça com `git revert` num branch `bugfix/*`, por PR |
| comecei a feature a partir do branch errado | `git rebase --onto develop <branch-errado> feature/x`, **só** se ainda não publicou. Se já publicou, abra outro branch a partir do `develop` e traga os commits com `git cherry-pick` |
| `git flow` diz "Not a gitflow-enabled repo yet" | rode `git flow init -d` (veja acima) |
| `git flow` diz que o `develop` ou o `master` não existe | `git checkout master && git checkout develop` para criá-los localmente a partir do remoto, e de novo `git flow init -d` |
| o release ou o hotfix terminou e o deploy não aconteceu | faltou o push: `git push origin master develop --tags` |
