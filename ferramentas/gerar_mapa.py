#!/usr/bin/env python3
"""
Gera o mapa da infraestrutura do StreamVibe (a imagem do topo da Home da wiki).

O conteúdo do mapa é o MAPA abaixo: um item por linha, dois espaços de
indentação por nível. As linhas sem indentação são os ramos principais e
começam com [lado cor]: lado = esquerda ou direita; cor = rosa, amarelo,
roxo, laranja ou um hexadecimal (#RRGGBB).

Uso (na raiz da wiki):

    python3 ferramentas/gerar_mapa.py

Gera images/mapa-infraestrutura.svg e, se o Playwright estiver instalado,
images/mapa-infraestrutura.png. Também imprime o mapa como lista em
Markdown, para colar na página "Mapa da Infraestrutura".

Precisa de Python 3.10+ e Pillow. Opcionais: fontTools (embute a fonte no
SVG, que então fica igual em qualquer computador) e Playwright com Chromium
(gera o PNG). Fonte: Inter SemiBold (https://rsms.me/inter/); informe outro
arquivo .otf/.ttf com --fonte.

NOTA (nov/2026): criado para substituir o mapa feito no Miro, que mostrava
o CI com Node/npm (o front virou repositório próprio) e só o compose.yaml.
O mapa agora sai de um texto versionado junto com a wiki: mudou a
infraestrutura, mude o MAPA, rode o script e faça commit das imagens.
"""

from __future__ import annotations

import argparse
import base64
import html
import io
import os
import sys
from dataclasses import dataclass, field

TITULO = "StreamVibe Infrastructure"
RODAPE = "Atualizado em nov/2026 · fonte: ferramentas/gerar_mapa.py (wiki)"

MAPA = """
[esquerda rosa] Ambientes
  Dev
    Como sobe
      docker compose up --build -d
      compose.yaml + compose.override.yaml
    Variável APP_ENV
      dev (APP_DEBUG=1)
    API
      http://localhost:8000 (Symfony CLI)
      Swagger em /pt_BR/api/docs
    Serviço de E-mail
      Contêiner Mailpit (axllent/mailpit)
      SMTP 1025 · interface 8025
      Sem autenticação
    Banco
      PostgreSQL 16 · banco app · porta 5432
      Dados em ./docker/db/data
    Segredos
      Cofre config/secrets/dev (com a chave, no git)
  Test
    Como sobe
      compose.test.yaml, sempre sozinho
      ./run-tests.sh all (uma suíte de cada vez)
    Variável APP_ENV
      test
    Serviço de E-mail
      Nenhum: MAILER_DSN=null://null
      E-mails lidos pelo coletor do Symfony
    Banco
      app_test em memória (tmpfs)
      127.0.0.1:5433
    Chaves JWT
      Par próprio em var/jwt-test
  Prod
    Onde roda
      Platform.sh (ambientes develop e master)
      ou Docker: nginx + PHP-FPM
    Variável APP_ENV
      prod (APP_DEBUG=0)
    Serviço de E-mail
      SMTP Hostinger externo
    Runtime Stability & Intelligence Monitoring
      Sentry.io
    Segredos
      Cofre config/secrets/prod
      Chave: SYMFONY_DECRYPTION_SECRET
[esquerda rosa] Gitflow
  Ferramenta
    git flow (CLI) ou plugin da IDE
    git flow init -d
  Branches fixos
    master: produção (deploy automático)
    develop: integração (deploy automático)
  Branches de trabalho
    Feature
      feature/<nome> · sai do develop
      volta por PR para o develop
    Bugfix
      bugfix/<nome> · sai do develop
      volta por PR para o develop
    Release
      release/<x.y.z> · sai do develop
      finish: master + tag + develop
    Hotfix
      hotfix/<x.y.z> · sai do master
      finish: master + tag + develop
    Support
      support/<nome> · versões antigas (sem uso hoje)
  Commits
    tipo: emoji descrição (padrão git-cz)
    feat · fix · refactor · chore · docs
    style · test · perf · ci
  Regra de ouro
    Nada de commit ou push direto em develop ou master
[esquerda amarelo] Platform.sh
  Serviços
    postgresql:16
      Disk: 1024 MB
      Database: "app"
      Endpoint: "app" com privilégio admin
  Aplicação
    Type
      php:8.4
    Runtime Ext
      apcu
      mbstring
      sodium
      ctype
      iconv
      pdo_pgsql
    Build flavor
      none
    Disk
      1024 MB
    Web Root
      public (expires 1h)
    Passthru
      /index.php
    Relationship
      database → database:app
    Mount
      /var/cache → local: var/cache
  Rotas
    https://{all}/ → app:http
    http://{all}/ → redireciona para https
  Hooks
    Build
      symfony cloud configurator
      NODE_VERSION=22 symfony-build
      secrets:decrypt-to-local --force
      composer dump-env prod
    Deploy
      symfony-deploy
  Crons
    Security-Check
      50 23 * * * (composer audit em produção)
    Clean-Expired-Sessions
      17,47 * * * * (php-session-clean)
  Variáveis necessárias
    SYMFONY_DECRYPTION_SECRET (visível no build)
    FRONTEND_UI_DOMAIN
    JWT_SECRET_KEY · JWT_PUBLIC_KEY · JWT_PASSPHRASE
[direita roxo] Serviços do Docker Compose
  Dev
    Arquivos
      compose.yaml + compose.override.yaml
    Rede
      streamvibe_network
    Banco-Postgres
      Container Name
        streamvibe_psql_database
      Imagem
        postgres:16-alpine
      Env
        POSTGRES_DB
        POSTGRES_USER
        POSTGRES_PASSWORD
      Healthcheck
        pg_isready
        Timeout: 5s
        Retries: 5
        Start Period: 60s
      Porta
        5432:5432
      Volume
        ./docker/db/data (bind mount, rw)
    Aplicação
      Container Name
        streamvibe_app
      Build
        "." + docker/Dockerfile.minimal
      Porta
        8000:8000
      Ambiente
        APP_ENV=dev · APP_DEBUG=1
        MAILER_DSN=smtp://mailer:1025
      Montagens
        src · config · templates · translations
      Depende de
        Postgres (service_healthy) · mailer
    Mailer
      Container Name
        mailer
      Imagem
        axllent/mailpit
      Portas
        1025 (SMTP) · 8025 (interface)
  Teste
    Arquivo
      compose.test.yaml (sempre sozinho)
    Projeto e rede
      streamvibe_test · streamvibe_test_network
    Banco-Postgres
      streamvibe_test_database
      Banco app_test em tmpfs (memória)
      127.0.0.1:5433
      Healthcheck pg_isready (2s, 30 tentativas)
    Aplicação
      streamvibe_test_app
      docker/Dockerfile.test (Xdebug coverage)
      Healthcheck: curl /health
      Montagens
        tests · src · config
        templates · translations
        migrations (só leitura)
  Produção
    Arquivo
      compose.prod.yaml
    Rede
      streamvibe_network_prod
    Nginx
      streamvibe_nginx_prod · nginx:alpine
      Portas 80 e 443
      Limite: contas 1 req/s · API 10 req/s
    Aplicação
      streamvibe_app_prod · PHP-FPM na 9000
      docker/Dockerfile (sem dependências de dev)
      Volume jwt_keys → config/jwt
      Healthcheck: cgi-fcgi /health
      Limite: 2 GB · 1 CPU
    Banco-Postgres
      streamvibe_psql_database_prod
      Banco streamvibe_prod
      Volume streamvibe_database_volume_prod
      Limite: 1 GB · 0,5 CPU
    Mailer
      streamvibe_mailer_prod · Mailpit
      Volume streamvibe_mailer_data_prod
  Entrypoint (todas as imagens)
    1. Gera as chaves JWT, se faltarem
    2. Aplica as migrations
    3. cache:clear
    4. Inicia o servidor
[direita laranja] CI/CD (GitHub Actions)
  Testes Symfony (symfony.yml)
    Gatilhos
      Push em branch sem "/" (develop, master)
      Pull request para branch sem "/" (develop, master)
    Serviços Efêmeros
      postgres:16-alpine (app_test)
      Mailpit
    Passos
      Checkout
      Setup-PHP@v2 (PHP 8.4 · intl, gd, pdo_pgsql, sodium, zip)
      Copy .env.test.local
      Cache Composer (vendor)
      composer install
      Cofre de teste + migrations (env=test)
      PHPUnit: Unit
      PHPUnit: Integration
      PHPUnit: Application
  Deploy em Platform.sh (deploy.yaml)
    Gatilhos
      Push em develop ou master
    Ambiente do GitHub
      StreamVibe
      Segredos
        PLATFORM_API_TOKEN
        PLATFORMSH_PROJECT_ID
        PLATFORMSH_SSH_HOST
    Passos
      Checkout (histórico completo)
      Instala CLI Platform.sh
      Configura Projeto Remoto
      Carrega Certificado SSH
      ssh-keyscan
      platform push -e ${{ github.ref_name }} -f
    Atenção
      Não espera os testes passarem
  Dependabot (dependabot.yml)
    composer · github-actions · docker
    Semanal, com PRs para o develop
"""

CORES = {
    "rosa": "#E8559A",
    "amarelo": "#EDB52B",
    "roxo": "#8B5CF6",
    "laranja": "#F5844C",
}

COR_TEXTO = "#3F3F46"
COR_RODAPE = "#9CA3AF"
TAMANHO_FONTE = 13
TAMANHO_TITULO = 15
ESPACO_FOLHA = 27        # distância vertical entre duas folhas
ESPACO_RAMO = 26         # espaço extra entre ramos principais
ESPACO_COLUNA = 56       # linha entre o fim de um texto e o começo do filho
ESPACO_CENTRO = 84       # linha entre o nó central e o ramo principal
MARGEM = 48


@dataclass
class No:
    texto: str
    filhos: list["No"] = field(default_factory=list)
    lado: str = ""
    cor: str = ""
    x: float = 0.0      # distância horizontal a partir da borda do nó central
    y: float = 0.0
    largura: float = 0.0


def ler_mapa(texto: str) -> list[No]:
    """Converte o MAPA (indentação de 2 espaços) na árvore de nós."""
    raizes: list[No] = []
    pilha: list[tuple[int, No]] = []

    for numero, linha in enumerate(texto.splitlines(), start=1):
        if not linha.strip():
            continue

        espacos = len(linha) - len(linha.lstrip(" "))
        if espacos % 2:
            sys.exit(f"Linha {numero}: indentação ímpar ({espacos} espaços).")
        nivel = espacos // 2
        conteudo = linha.strip()

        if nivel == 0:
            if not conteudo.startswith("[") or "]" not in conteudo:
                sys.exit(f"Linha {numero}: ramo principal sem [lado cor].")
            cabecalho, nome = conteudo[1:].split("]", 1)
            lado, cor = cabecalho.split()
            if lado not in ("esquerda", "direita"):
                sys.exit(f"Linha {numero}: lado deve ser esquerda ou direita.")
            no = No(nome.strip(), lado=lado, cor=CORES.get(cor, cor))
            raizes.append(no)
            pilha = [(0, no)]
            continue

        while pilha and pilha[-1][0] >= nivel:
            pilha.pop()
        if not pilha or pilha[-1][0] != nivel - 1:
            sys.exit(f"Linha {numero}: pulou um nível de indentação.")

        pai = pilha[-1][1]
        no = No(conteudo, lado=pai.lado, cor=pai.cor)
        pai.filhos.append(no)
        pilha.append((nivel, no))

    return raizes


class Medidor:
    """Largura do texto em pixels, com a mesma fonte usada no desenho."""

    def __init__(self, caminho_fonte: str) -> None:
        from PIL import ImageFont

        self._fontes = {
            TAMANHO_FONTE: ImageFont.truetype(caminho_fonte, TAMANHO_FONTE),
            TAMANHO_TITULO: ImageFont.truetype(caminho_fonte, TAMANHO_TITULO),
        }

    def largura(self, texto: str, tamanho: int = TAMANHO_FONTE) -> float:
        return float(self._fontes[tamanho].getlength(texto))


def posicionar(raizes: list[No], medidor: Medidor, meia_largura_centro: float) -> tuple[float, float]:
    """Calcula x e y de todos os nós; devolve a altura de cada lado."""

    def medir(no: No) -> None:
        no.largura = medidor.largura(no.texto)
        for filho in no.filhos:
            medir(filho)

    def colocar_x(no: No, x: float) -> None:
        no.x = x
        for filho in no.filhos:
            colocar_x(filho, x + no.largura + ESPACO_COLUNA)

    alturas = {}
    for lado in ("esquerda", "direita"):
        cursor = 0.0
        ramos = [r for r in raizes if r.lado == lado]

        def colocar_y(no: No) -> None:
            nonlocal cursor
            if not no.filhos:
                no.y = cursor
                cursor += ESPACO_FOLHA
                return
            for filho in no.filhos:
                colocar_y(filho)
            no.y = (no.filhos[0].y + no.filhos[-1].y) / 2

        for indice, ramo in enumerate(ramos):
            medir(ramo)
            colocar_x(ramo, meia_largura_centro + ESPACO_CENTRO)
            if indice:
                cursor += ESPACO_RAMO
            colocar_y(ramo)

        alturas[lado] = cursor - ESPACO_FOLHA

    return alturas["esquerda"], alturas["direita"]


def todos(no: No):
    yield no
    for filho in no.filhos:
        yield from todos(filho)


def curva(x1: float, y1: float, x2: float, y2: float) -> str:
    meio = (x2 - x1) / 2
    return f"M{x1:.1f},{y1:.1f} C{x1 + meio:.1f},{y1:.1f} {x2 - meio:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"


def fonte_embutida(caminho_fonte: str, textos: list[str]) -> str | None:
    """Subconjunto da fonte (só os caracteres usados) em WOFF, em base64."""
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        return None

    fonte = TTFont(caminho_fonte)
    opcoes = subset.Options()
    opcoes.flavor = "woff"
    opcoes.layout_features = ["*"]
    subconjunto = subset.Subsetter(options=opcoes)
    subconjunto.populate(text="".join(set("".join(textos))))
    subconjunto.subset(fonte)
    fonte.flavor = "woff"
    saida = io.BytesIO()
    fonte.save(saida)
    return base64.b64encode(saida.getvalue()).decode("ascii")


def desenhar(raizes: list[No], caminho_fonte: str) -> tuple[str, int, int]:
    medidor = Medidor(caminho_fonte)
    largura_titulo = medidor.largura(TITULO, TAMANHO_TITULO)
    meia_largura_centro = largura_titulo / 2 + 22
    altura_esquerda, altura_direita = posicionar(raizes, medidor, meia_largura_centro)

    altura_util = max(altura_esquerda, altura_direita)
    centro_y = MARGEM + altura_util / 2
    deslocamento = {
        "esquerda": centro_y - altura_esquerda / 2,
        "direita": centro_y - altura_direita / 2,
    }

    alcance = {"esquerda": 0.0, "direita": 0.0}
    for raiz in raizes:
        for no in todos(raiz):
            no.y += deslocamento[no.lado]
            alcance[no.lado] = max(alcance[no.lado], no.x + no.largura)

    centro_x = MARGEM + alcance["esquerda"]
    largura_total = int(centro_x + alcance["direita"] + MARGEM)
    altura_total = int(MARGEM * 2 + altura_util + 28)

    def x_tela(no: No, distancia: float) -> float:
        return centro_x - distancia if no.lado == "esquerda" else centro_x + distancia

    linhas: list[str] = []
    textos: list[str] = []

    for raiz in raizes:
        sinal = -1 if raiz.lado == "esquerda" else 1
        inicio = centro_x + sinal * meia_largura_centro
        fim = x_tela(raiz, raiz.x - 6)
        linhas.append(
            f'<path d="{curva(inicio, centro_y, fim, raiz.y)}" stroke="{raiz.cor}" stroke-width="1.6" fill="none"/>'
        )

        for no in todos(raiz):
            ancora = "end" if no.lado == "esquerda" else "start"
            textos.append(
                f'<text x="{x_tela(no, no.x):.1f}" y="{no.y:.1f}" text-anchor="{ancora}">{html.escape(no.texto)}</text>'
            )
            for filho in no.filhos:
                saida = x_tela(no, no.x + no.largura + 6)
                chegada = x_tela(filho, filho.x - 6)
                linhas.append(
                    f'<path d="{curva(saida, no.y, chegada, filho.y)}" stroke="{no.cor}" stroke-width="1.2" fill="none"/>'
                )

    fonte = fonte_embutida(caminho_fonte, [TITULO, RODAPE] + [n.texto for r in raizes for n in todos(r)])
    estilo_fonte = (
        f"@font-face{{font-family:'MapaInter';src:url(data:font/woff;base64,{fonte}) format('woff');}}"
        if fonte
        else ""
    )

    caixa_largura = meia_largura_centro * 2
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura_total}" height="{altura_total}" viewBox="0 0 {largura_total} {altura_total}">
<title>{html.escape(TITULO)}</title>
<style>{estilo_fonte}
text{{font-family:'MapaInter','Inter','Segoe UI',Arial,sans-serif;font-weight:600;font-size:{TAMANHO_FONTE}px;fill:{COR_TEXTO};dominant-baseline:central;}}
.titulo{{font-size:{TAMANHO_TITULO}px;}}
.rodape{{font-size:{TAMANHO_FONTE - 1}px;fill:{COR_RODAPE};font-weight:600;}}
</style>
<rect width="100%" height="100%" fill="#FFFFFF"/>
{chr(10).join(linhas)}
<rect x="{centro_x - caixa_largura / 2:.1f}" y="{centro_y - 20:.1f}" width="{caixa_largura:.1f}" height="40" rx="20" fill="#FFFFFF" stroke="{CORES['rosa']}" stroke-width="1.6"/>
<text class="titulo" x="{centro_x:.1f}" y="{centro_y:.1f}" text-anchor="middle">{html.escape(TITULO)}</text>
{chr(10).join(textos)}
<text class="rodape" x="{MARGEM}" y="{altura_total - MARGEM / 2:.1f}">{html.escape(RODAPE)}</text>
</svg>
"""
    return svg, largura_total, altura_total


def gerar_png(caminho_svg: str, caminho_png: str, largura: int, altura: int, escala: float) -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False

    with sync_playwright() as playwright:
        navegador = playwright.chromium.launch()
        pagina = navegador.new_page(
            viewport={"width": largura, "height": altura},
            device_scale_factor=escala,
        )
        pagina.goto("file://" + os.path.abspath(caminho_svg))
        pagina.screenshot(path=caminho_png, clip={"x": 0, "y": 0, "width": largura, "height": altura})
        navegador.close()

    # 256 cores bastam para texto e linhas sobre fundo branco, e o arquivo
    # cai para cerca de um terço do tamanho, sem diferença visível.
    from PIL import Image

    with Image.open(caminho_png) as imagem:
        reduzida = imagem.convert("RGB").quantize(
            colors=256,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
        )
    reduzida.save(caminho_png, optimize=True)
    return True


def em_markdown(raizes: list[No]) -> str:
    linhas: list[str] = []

    def escapar(texto: str) -> str:
        # <nome> viraria tag HTML, "* * *" viraria ênfase e "1. " no começo
        # viraria uma lista numerada dentro do item.
        texto = texto.replace("\\", "\\\\").replace("*", "\\*")
        texto = texto.replace("<", "&lt;").replace(">", "&gt;")
        if texto[:1].isdigit() and ". " in texto[:4]:
            texto = texto.replace(". ", "\\. ", 1)
        return texto

    def escrever(no: No, nivel: int) -> None:
        linhas.append(f"{'  ' * nivel}- {escapar(no.texto)}")
        for filho in no.filhos:
            escrever(filho, nivel + 1)

    for raiz in raizes:
        linhas.append(f"### {raiz.texto}\n")
        for filho in raiz.filhos:
            escrever(filho, 0)
        linhas.append("")
    return "\n".join(linhas)


def main() -> None:
    pasta_imagens = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images")
    argumentos = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    argumentos.add_argument("--fonte", default="/usr/share/fonts/opentype/inter/Inter-SemiBold.otf")
    argumentos.add_argument("--saida", default=pasta_imagens, help="pasta das imagens geradas")
    argumentos.add_argument("--escala", type=float, default=2.0, help="densidade do PNG (2 = nítido ao ampliar)")
    argumentos.add_argument("--markdown", action="store_true", help="imprime o mapa como lista em Markdown")
    opcoes = argumentos.parse_args()

    raizes = ler_mapa(MAPA)

    if opcoes.markdown:
        print(em_markdown(raizes))
        return

    svg, largura, altura = desenhar(raizes, opcoes.fonte)
    caminho_svg = os.path.join(opcoes.saida, "mapa-infraestrutura.svg")
    with open(caminho_svg, "w", encoding="utf-8") as arquivo:
        arquivo.write(svg)
    print(f"SVG: {caminho_svg} ({largura}x{altura})")

    caminho_png = os.path.join(opcoes.saida, "mapa-infraestrutura.png")
    if gerar_png(caminho_svg, caminho_png, largura, altura, opcoes.escala):
        print(f"PNG: {caminho_png}")
    else:
        print("PNG não gerado: instale o Playwright (pip install playwright && playwright install chromium).")


if __name__ == "__main__":
    main()
