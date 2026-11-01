Estes princípios explicam **por que** o código é do jeito que é. Quando bater uma dúvida que nenhuma outra página responde, a resposta costuma estar aqui. Eles valem para quem escreve código, para quem revisa e para esta wiki.

## 1. Tudo espelhado

> Quem achou uma peça de uma funcionalidade acha todas as outras sem procurar.

Toda funcionalidade é montada com **as mesmas peças, nos mesmos lugares e com os mesmos nomes** em cada camada. O nome vem do caso de uso. Se o caso de uso é `GetPersonExternalIds`, existem exatamente estes arquivos:

| Peça | Caminho |
|---|---|
| entrada | `src/Application/Person/DTO/ExternalIds/Request/GetPersonExternalIdsRequest.php` |
| saída | `src/Application/Person/DTO/ExternalIds/Response/GetPersonExternalIdsResponse.php` |
| caso de uso | `src/Application/Person/UseCase/ExternalIds/GetPersonExternalIdsUseCase.php` |
| controller HTTP | `src/Infrastructure/Http/Controller/Person/ExternalIds/GetPersonExternalIdsController.php` |
| rota + Swagger | `src/Infrastructure/ApiPlatform/Person/ExternalIds/GetPersonExternalIdsEntryPoint.php` |
| corpo de sucesso | `src/Infrastructure/ApiPlatform/Person/ExternalIds/Model/GetPersonExternalIdsOutput.php` |
| teste de API | `tests/Application/Api/Person/PersonApiTest.php` |

Repare no padrão `<Módulo>/<Funcionalidade>` (`Person/ExternalIds`), repetido nas três árvores. Antes de criar qualquer arquivo, **ache o equivalente que já existe e copie a forma dele**: estrutura, docblock, nomes de parâmetros e ordem dos métodos. Se o novo arquivo fica diferente do vizinho, ou há um bom motivo (e ele vai numa `NOTA`), ou é um erro.

**Por quê:** o projeto fica previsível. Um arquivo novo não exige aprender nada novo, a revisão compara com o vizinho, e falta de peça salta aos olhos.

## 2. Um fluxo só: Gitflow

> Todo mundo trabalha do mesmo jeito, então ninguém se perde.

Organização é um dos pontos fortes do projeto, e ela vale para o trabalho tanto quanto para o código:
- **Toda mudança nasce num branch do Gitflow:**
  - `feature/` ou `bugfix/`, a partir do `develop`;
  - `hotfix/`, a partir do `master`;
  - `release/`, para virar versão.
- **Feature e bugfix entram no `develop` por pull request**, com o CI verde e revisão.
- **`develop` e `master` nunca recebem commit direto.** Push neles publica: o deploy no Platform.sh é automático.
- **Commit no formato `tipo: emoji descrição`** (`feat: 🎸 …`, `fix: 🐛 …`).

**Por quê:** com todo mundo no mesmo fluxo, o `develop` está sempre pronto para integrar, o `master` é sempre o que está em produção, e o histórico conta a história do projeto. O atalho de uma pessoa vira o problema de todas. Veja [Git e Contribuição](Git-e-Contribuição).

## 3. Clean Architecture de verdade

Três camadas, com dependências apontando só para dentro:

```
Infrastructure  ──►  Application  ──►  Domain
(Symfony, HTTP,      (casos de uso,     (entidades,
 Doctrine, TMDB)      DTOs, portas)      exceções, contratos)
```

- **Domain** não importa nada da Application nem da Infrastructure. Nem atributos do Doctrine: o mapeamento das entidades fica em XML, na Infrastructure.
- **Application** conhece o Domain e as próprias **portas** (interfaces como `MovieDatabaseGatewayInterface` e `EmailVerificationInterface`). Não sabe que existe Symfony HTTP, Doctrine ou TMDB.
- **Infrastructure** implementa as portas (`TmdbApiService`, `EmailVerifier`…) e liga tudo ao framework.

Detalhes em [Arquitetura](Arquitetura). **Por quê:** trocar o TMDB, o banco ou o framework mexe só na Infrastructure, e um caso de uso se testa sem rede e sem banco.

## 4. O contrato é honesto

- O JSON que a API devolve é **exatamente** o que o Swagger documenta. O `OpenApiContractTest` quebra se os dois se separarem.
- **Uma fonte só para cada coisa:**
  - o Request DTO tem as regras de validação **e** é o corpo documentado no Swagger;
  - o Output é a resposta real **e** o schema do Swagger.
- **JSON sem redundância:** nada de devolver a mesma lista duas vezes (o antigo `results` ao lado de `videos`), contagens que o cliente tira do tamanho da lista (`cast_count`) ou subconjuntos que são só um filtro (`directors`). Cada informação aparece uma vez. A única exceção consciente são `trailers`, `teasers` e `clips` nos vídeos de um filme (veja [Decisões e Pendências](Decisões-e-Pendências)).
- **Envelope fixo:** sucesso é sempre `{"success": true, "data": {...}, "message": "..."}`; erro é sempre `{"success": false, "error": {...}}`.

## 5. Falhar alto, nunca em silêncio

- Nada de fallback silencioso. Se um DTO não tem mapeamento para a resposta, a requisição falha com um erro claro, em vez de cair num formato improvisado.
- Controller **não tem `try/catch`**. A exceção de domínio sobe até o `ExceptionListener`, que responde com o status certo (400, 404, 409, 503…). Um `catch (Exception)` genérico transformava tudo em 500 e escondia a causa.
- Se o email não pôde ser enviado, a resposta é **503**, não um 200 que finge que deu certo.

## 6. Nada some sem motivo, e toda mudança diz o porquê

- **Só se remove algo que não faz sentido, que quebra e que não será usado no futuro.** Na dúvida, fica, com uma nota explicando por que parece sobrar (veja [Decisões e Pendências](Decisões-e-Pendências)).
- Toda mudança relevante deixa um comentário **`NOTA (mês/ano)`** no próprio arquivo: o que era, o que mudou e por quê. O histórico das decisões fica onde o código está, e quem lê o arquivo entende a forma atual sem garimpar o `git log`. Formato em [Convenções de Código](Convenções-de-Código).

## 7. Arquivos completos

Ao trocar código entre pessoas (patch, revisão, pacote), entregue **o arquivo inteiro**, nunca "o resto fica igual". Isso elimina a pergunta "onde isto encaixa?", evita colar pela metade e permite comparar arquivo com arquivo.

## 8. Seguro por padrão

- Toda rota da API exige JWT, **exceto** as que estão explicitamente liberadas no `security.yaml`.
- Quem acessa um recurso de outra pessoa precisa ser dono ou `ROLE_ADMIN` (exemplo: `GET /reset-password/requests/{userId}`).
- Segredos nunca entram em imagem Docker nem no git, exceto os cofres de dev e de teste, que só abrem em dev e em teste.

Veja [Autenticação e Segurança](Autenticação-e-Segurança) e [Configuração e Segredos](Configuração-e-Segredos).

## 9. Teste prova, não decora

- Endpoint novo vem com **teste de API** (HTTP de verdade, banco de verdade), não só com teste unitário do caso de uso.
- Bug corrigido vem com o teste que o teria pegado.
- Os testes rodam **uma suíte de cada vez** (`./run-tests.sh`).

Veja [Testes](Testes).

## 10. Atenção aos detalhes

"Lembre-se de sempre prestar bastante atenção" é regra do projeto, não frase de efeito. Na prática:
- comece pelo branch certo (`git flow feature start …`);
- leia o arquivo equivalente antes de escrever;
- confira nomes, tipos e mensagens;
- rode os testes;
- abra o Swagger e compare com a resposta real;
- atualize esta wiki junto com o código.

É mais barato que o retrabalho.
