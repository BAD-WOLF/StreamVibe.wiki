[![Mapa da infraestrutura do StreamVibe: ambientes, Gitflow, Platform.sh, serviços do Docker Compose e CI/CD](https://raw.githubusercontent.com/wiki/BAD-WOLF/StreamVibe/images/mapa-infraestrutura.png)](https://raw.githubusercontent.com/wiki/BAD-WOLF/StreamVibe/images/mapa-infraestrutura.png)

<sub>Mapa da infraestrutura (nov/2026). Clique para ampliar. A explicação, a versão em texto e o jeito de atualizar estão em [Mapa da Infraestrutura](Mapa-da-Infraestrutura).</sub>

![StreamVibe Logo](https://github.com/user-attachments/assets/d2b950eb-5e2c-4944-ab84-70f41b3480dd)

Esta wiki é a documentação oficial do **StreamVibe**: tudo o que alguém precisa para entender, rodar, manter e evoluir o projeto, mesmo sem nunca ter visto o código. Se uma dúvida não tem resposta aqui, a documentação está incompleta. Complete-a (veja [Git e Contribuição](Git-e-Contribuição)).

## Nunca viu o projeto?

Comece por **[Comece Aqui](Comece-Aqui)**. É uma trilha em ordem, do zero até o primeiro endpoint escrito, que diz o que ler, o que rodar e o que conferir em cada passo.

## O StreamVibe em 30 segundos

- Plataforma de streaming de filmes e séries, dividida em **três repositórios**:
  - o **backend** (este, [`BAD-WOLF/StreamVibe`](https://github.com/BAD-WOLF/StreamVibe)), uma API REST em PHP 8.4 com Symfony e API Platform;
  - o **frontend** ([`BAD-WOLF/react-front-streamvibe`](https://github.com/BAD-WOLF/react-front-streamvibe)), em React com TypeScript e Vite;
  - esta **wiki**.
- Os dados de filmes e pessoas vêm do **TMDB** em tempo real. O banco próprio (PostgreSQL) guarda só contas, tokens de renovação e pedidos de troca de senha.
- A conta tem cadastro com confirmação por email, login com JWT e refresh token, e troca de senha por link.
- O código segue **Clean Architecture** com uma regra forte de **espelhamento**: cada funcionalidade tem as mesmas peças, nos mesmos lugares e com os mesmos nomes, em todas as camadas. Veja [Filosofia do Projeto](Filosofia-do-Projeto).
- O trabalho segue o **Gitflow**: toda mudança nasce num branch `feature/`, `bugfix/`, `release/` ou `hotfix/`, e `develop` e `master` publicam sozinhos. Veja [Git e Contribuição](Git-e-Contribuição).

## Mapa da wiki

| Você quer… | Leia |
|---|---|
| entender o que é o projeto e como as peças se ligam | [Visão Geral](Visão-Geral) |
| ver a infraestrutura inteira numa figura | [Mapa da Infraestrutura](Mapa-da-Infraestrutura) |
| rodar o projeto na sua máquina | [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento) |
| os comandos que se usa todo dia | [Comandos do Dia a Dia](Comandos-do-Dia-a-Dia) |
| saber **como pensar** antes de escrever código | [Filosofia do Projeto](Filosofia-do-Projeto) |
| trabalhar com Git: branches, commits, pull requests e releases | [Git e Contribuição](Git-e-Contribuição) |
| entender as camadas e as pastas | [Arquitetura](Arquitetura) |
| ver uma requisição de ponta a ponta | [Ciclo de uma Requisição](Ciclo-de-uma-Requisição) |
| as regras de nome, DTO, docblock e comentário | [Convenções de Código](Convenções-de-Código) |
| criar um endpoint novo do jeito certo | [Como Criar um Endpoint](Como-Criar-um-Endpoint) |
| consultar um endpoint (entrada, saída, erros) | [Referência da API](Referência-da-API) |
| entender um erro que a API devolveu | [Tratamento de Erros](Tratamento-de-Erros) |
| login, JWT, rotas públicas e protegidas | [Autenticação e Segurança](Autenticação-e-Segurança) |
| rodar ou escrever testes | [Testes](Testes) |
| variáveis de ambiente, cofres e chaves | [Configuração e Segredos](Configuração-e-Segredos) |
| Docker: dev, teste e produção | [Docker e Ambientes](Docker-e-Ambientes) |
| como o código chega à produção | [CI/CD e Deploy](CI-CD-e-Deploy) |
| integrar com o frontend | [Frontend](Frontend) |
| resolver um problema | [Solução de Problemas](Solução-de-Problemas) |
| saber o que já foi decidido e o que está em aberto | [Decisões e Pendências](Decisões-e-Pendências) |

A barra lateral, à direita, tem todas as páginas, agrupadas na ordem em que fazem sentido.

## Regras de ouro

1. **Siga o Gitflow.** Todo trabalho nasce num branch do fluxo (`git flow feature start …`) e entra no `develop` por pull request. Nada de commit direto no `develop` ou no `master`: push neles publica. Veja [Git e Contribuição](Git-e-Contribuição).
2. **Espelhe.** Antes de criar qualquer arquivo, ache o equivalente que já existe e copie a forma dele: pasta, nome, estrutura e docblock.
3. **Clean Architecture de verdade.** O Domain não conhece ninguém; a Application conhece só o Domain e as próprias portas (interfaces); a Infrastructure implementa as portas.
4. **Nada some sem motivo.** Só remova algo que não faz sentido, quebra e não será usado no futuro. Ao mudar algo, registre o porquê num comentário `NOTA (mês/ano)`.
5. **O contrato é sagrado.** O JSON que a API devolve é exatamente o que o Swagger documenta, e um teste garante isso.
6. **Teste junto.** Endpoint novo vem com teste de API. Os testes rodam uma suíte de cada vez (`./run-tests.sh`).
