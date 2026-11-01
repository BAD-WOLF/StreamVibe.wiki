O **Symfony CLI** é a ferramenta de linha de comando do Symfony: servidor local (`symfony serve`), checagem de requisitos e atalhos para o console. Saiba mais em <https://symfony.com/download>.

> [!NOTE]
> **Com Docker, você não precisa dele.** As imagens de dev e de teste já trazem o Symfony CLI instalado (é ele que serve a API na porta 8000). Instale na sua máquina só se for rodar a API sem Docker (veja [Ambiente de Desenvolvimento](Ambiente-de-Desenvolvimento#sem-docker-opcional)).

## Linux (e WSL)

**Instalador** (`wget` ou `curl`):

```sh
wget https://get.symfony.com/cli/installer -O - | bash
# ou
curl -sS https://get.symfony.com/cli/installer | bash
```

**Debian e Ubuntu** (APT); é o mesmo método que as imagens Docker do projeto usam:

```sh
curl -1sLf 'https://dl.cloudsmith.io/public/symfony/stable/setup.deb.sh' | sudo -E bash
sudo apt install symfony-cli
```

**Fedora, CentOS, SUSE e Red Hat** (YUM/DNF; nas versões antigas, `yum` no lugar de `dnf`):

```sh
curl -1sLf 'https://dl.cloudsmith.io/public/symfony/stable/setup.rpm.sh' | sudo -E bash
sudo dnf install symfony-cli
```

**Alpine** (APK):

```sh
sudo apk add --no-cache bash
curl -1sLf 'https://dl.cloudsmith.io/public/symfony/stable/setup.alpine.sh' | sudo -E bash
sudo apk add symfony-cli
```

**Homebrew:** `brew install symfony-cli/tap/symfony-cli`

**Binários prontos**, para `386`, `amd64`, `arm64` e `armv6`: <https://github.com/symfony/cli>. Os pacotes são hospedados pelo [Cloudsmith](https://cloudsmith.io/).

## macOS

```sh
brew install symfony-cli/tap/symfony-cli
# ou pelo instalador
curl -sS https://get.symfony.com/cli/installer | bash
```

## Windows

O projeto roda no **WSL2**, então prefira instalar dentro dele, com os comandos de Linux acima. Se precisar no Windows mesmo:

```sh
scoop install symfony-cli
# ou
choco install symfony-cli
```

> [!NOTE]
> Sem o Scoop, instale-o pelo PowerShell:
> ```shell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression
> ```

## Conferir

```sh
symfony version
symfony check:requirements    # na pasta do projeto: confere PHP e extensões
```
