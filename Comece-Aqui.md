Uma trilha para quem nunca viu o projeto. Siga na ordem: cada etapa supõe a anterior. Ao fim você terá o projeto rodando, saberá como o código pensa e terá escrito um endpoint completo do jeito do projeto.

> [!NOTE]
> Tempo estimado: um dia para as etapas 1 a 3 e mais um ou dois para a 4. Não pule a etapa 2: é ela que evita retrabalho em revisão.

## Etapa 1 — Entender o que é o projeto (45 min)

1. Leia a [Visão Geral](Visão-Geral): o que o StreamVibe faz, quais são os três repositórios e como se ligam.
2. Leia a [Filosofia do Projeto](Filosofia-do-Projeto). É curta e é a página mais importante da wiki: ela explica **por que** o código é do jeito que é. Quase toda dúvida de "onde coloco isto?" ou "como nomeio isto?" se resolve com ela.
3. Leia [Git e Contribuição](Git-e-Contribuição). O projeto segue o **Gitflow** à risca, e você vai usá-lo já na etapa 4. Guarde a regra principal: toda mudança nasce num branch do fluxo, e `develop` e `master` nunca recebem commit direto, porque push neles publica.
4. Dê uma olhada no [Mapa da Infraestrutura](Mapa-da-Infraestrutura): é a figura do topo da Home, explicada.

## Etapa 2 — Rodar na sua máquina (1 h)

Siga o [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento) até o fim. Você estará pronto quando conseguir marcar tudo:

- [ ] `curl http://localhost:8000/health` responde `{"status":"ok"}`
- [ ] o Swagger abre em <http://localhost:8000/pt_BR/api/docs>
- [ ] você criou uma conta, recebeu o email no Mailpit (<http://localhost:8025>) e confirmou pelo link
- [ ] o login (`POST /api/login_check`) devolveu um `token`
- [ ] com o token, `GET /pt_BR/api/movies/popular` devolveu filmes
- [ ] o stack de teste subiu e `./run-tests.sh all` terminou sem falhas (veja [Testes](Testes))
- [ ] o Gitflow está configurado no seu clone: `git flow init -d` feito, e `git config --get-regexp gitflow` mostra `master` e `develop`

Deixe aberta a página [Comandos do Dia a Dia](Comandos-do-Dia-a-Dia): é a cola dos comandos que você vai usar sempre.

## Etapa 3 — Entender como o código pensa (3 a 4 h)

Leia nesta ordem, com o código aberto ao lado:

1. [Arquitetura](Arquitetura): as três camadas (Domain, Application e Infrastructure), quem pode depender de quem e onde fica cada coisa.
2. [Ciclo de uma Requisição](Ciclo-de-uma-Requisição): uma requisição real (`GET /movies/popular`) passando arquivo por arquivo até virar JSON. **Abra cada arquivo citado.**
3. [Convenções de Código](Convenções-de-Código): nomes, formato dos DTOs, docblocks e comentários `NOTA`.
4. [Auto-Mapping](Auto-Mapping), [Validação](Validação) e [Tratamento de Erros](Tratamento-de-Erros): as três peças que todo endpoint usa.
5. As páginas de funcionalidade que tocam a sua tarefa: [Autenticação e Segurança](Autenticação-e-Segurança), [Cadastro e Verificação de Email](Cadastro-e-Verificação-de-Email), [Troca de Senha](Troca-de-Senha), [Filmes e Pessoas](Filmes-e-Pessoas) e [Imagens](Imagens).
6. [Testes](Testes): como a suíte é organizada e o que cada tipo de teste garante.

## Etapa 4 — Exercício: escrever um endpoint de verdade (meio dia)

O melhor jeito de fixar é fazer. Comece como qualquer trabalho de verdade, pelo Gitflow:

```bash
git checkout develop && git pull origin develop
git flow feature start onboarding-<seu-nome>
```

> [!IMPORTANT]
> 🔀 **Gitflow:** mesmo sendo um exercício, ele nasce pelo fluxo. É o hábito que importa. Este branch não vai para o `develop`: não abra pull request. No fim, apague-o com `git checkout develop && git flow feature delete -f onboarding-<seu-nome>`.

> **Exercício:** criar `GET /{_locale}/api/movies/upcoming`, os próximos lançamentos, com `?page=` e `?language=`. Ele usa o endpoint `/movie/upcoming` do TMDB.

É praticamente um espelho do `GET /movies/now-playing`, então dá para seguir o [Como Criar um Endpoint](Como-Criar-um-Endpoint) copiando a forma dos arquivos do NowPlaying, peça por peça. Você terminou quando:

- [ ] a rota aparece no Swagger com parâmetros, resposta e erros documentados
- [ ] a resposta real tem o mesmo formato das outras listas (`data.movies`, paginação achatada)
- [ ] sem token a rota responde 401; com `?page=0` responde 400
- [ ] existe um teste de API cobrindo sucesso, validação e autenticação
- [ ] `./run-tests.sh all` passa, incluindo o `OpenApiContractTest`
- [ ] os commits seguem o formato `feat: 🎸 …` (veja [Git e Contribuição](Git-e-Contribuição#commits))

## Quando travar

1. [Solução de Problemas](Solução-de-Problemas) tem os erros mais comuns, com a causa e a correção.
2. [Decisões e Pendências](Decisões-e-Pendências) explica escolhas que parecem estranhas à primeira vista e lista o que ainda está em aberto.
3. O [Glossário](Glossário) define os termos internos (EntryPoint, Output, porta, espelho…).
4. Procure um arquivo parecido com o que você precisa: o projeto é espelhado de propósito, e quase sempre já existe um modelo.

E quando aprender algo que não estava aqui, atualize a página certa. A wiki é de todos.
