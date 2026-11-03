<div align="center">
  <img src="https://github.com/user-attachments/assets/532de562-34ce-4543-a50e-c97b8059f5d2" >
</div>

> [!IMPORTANT]
> **Esta página foi substituída** e fica só para quem chegar por um link antigo. Ela descrevia o front **dentro** do Symfony, com Symfony UX React, Stimulus e templates Twig montando os componentes. Essa arquitetura não existe mais.

## Onde está cada coisa agora

| Você procurava… | Leia |
|---|---|
| como o front é hoje, como rodar, como ele fala com a API e o que ainda depende do backend | [Frontend](Frontend) |
| a arquitetura, as telas e o guia de desenvolvimento do front | a [wiki do front](https://github.com/BAD-WOLF/react-front-streamvibe/wiki) |
| o repositório do front | [`BAD-WOLF/react-front-streamvibe`](https://github.com/BAD-WOLF/react-front-streamvibe) |
| como o backend e o front andam juntos no Gitflow | [Git e Contribuição](Git-e-Contribuição#submódulos-front-e-wiki) |

## O que mudou desde este guia

- **jun/2025:** as telas Twig saíram, e o backend virou só API.
- **set/2025:** o front virou uma SPA independente (React 19, TypeScript, Vite, Tailwind, react-router), num repositório próprio, incluído no backend como submódulo em `assets/react`.
- **Hoje:** não há `react_component()`, Stimulus nem `assets/react/controllers`. O front se organiza por funcionalidade (`src/features/<funcionalidade>/{components,hooks,pages,services,types,utils}`), com os tipos compartilhados em `src/shared/types`.
- **Continua valendo deste guia:** tudo tipado, sem tipo implícito, e tipos reaproveitados num lugar só. Hoje esse lugar é `src/shared/types`.
