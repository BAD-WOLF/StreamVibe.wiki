<div align="center">
    <img src="https://github.com/user-attachments/assets/c9ba0787-6bb5-4d79-b54d-071f53084e1a" style="display: block; margin: auto;">
</div>

> [!IMPORTANT]
> **Esta página foi substituída** e fica só para quem chegar por um link antigo. Ela descrevia um projeto que não existe mais: com `npm install`, Webpack Encore e o front dentro do Symfony.

## Onde está cada coisa agora

| Você procurava… | Leia |
|---|---|
| rodar o projeto do zero (Docker, segredos, primeira conta, testes) | [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento) |
| a trilha completa para quem está chegando | [Comece Aqui](Comece-Aqui) |
| os arquivos compose, as imagens e a produção em Docker | [Docker e Ambientes](Docker-e-Ambientes) |
| rodar sem Docker | [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento#sem-docker-opcional) |
| o front | [Frontend](Frontend) |
| como trabalhar com Git (Gitflow) | [Git e Contribuição](Git-e-Contribuição) |

## O que mudou desde este guia

- **O front saiu do backend** (set/2025). Hoje ele é o repositório `react-front-streamvibe`, com Vite e Docker próprios. Não há mais `npm install` nem `npm run dev` no backend.
- **O Docker é o caminho padrão:** `docker compose up --build -d`. O `compose.yaml` sozinho não é mais "o modo de produção": a produção em Docker usa o `compose.prod.yaml` (veja [Docker e Ambientes](Docker-e-Ambientes)).
- **As atualizações automáticas de dependências**, que este guia anunciava, existem: o Dependabot abre PRs para o `develop` toda semana (veja [CI/CD e Deploy](CI-CD-e-Deploy)).
- **O clone precisa dos submódulos** (`--recurse-submodules`) e do Gitflow configurado (`git flow init -d`).
