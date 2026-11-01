A API tem um **proxy** para as imagens do CDN do TMDB (`image.tmdb.org`): ela baixa a imagem no tamanho pedido e a devolve no formato escolhido (os bytes, um JSON com base64 ou um redirecionamento), recomprimindo JPEG se você pedir.

## Antes de tudo: talvez você nem precise do proxy

Toda resposta de filme e de pessoa já traz **URLs prontas do CDN do TMDB** (`poster_url`, `backdrop_url`, `url_w500`, `profile_url`…; veja [Filmes e Pessoas](Filmes-e-Pessoas#os-campos-calculados)). Para exibir uma imagem num `<img>`, use essas URLs direto.

As rotas de imagem da API **exigem JWT**, e o navegador não manda o `Authorization` num `<img src>`. Por isso, `<img src="http://localhost:8000/pt_BR/api/image/w500/x.jpg">` responde 401. O proxy serve para quando o cliente busca a imagem por código, com o token:
- `format=base64`, que devolve um *data URI* pronto para o `src`;
- `format=binary`, que se transforma em `URL.createObjectURL(blob)`.

## Os endpoints

Todos 🔒. Detalhes na [Referência da API](Referência-da-API).

| Rota (`/{locale}/api…`) | O que faz | Formato padrão |
|---|---|---|
| `GET /image/{size}/{endpoint}` | a imagem no tamanho pedido | `base64` (JSON) |
| `GET /image/{endpoint}` | a imagem no tamanho original | `binary` (os bytes) |
| `GET /images/info/{endpoint}?size=` | a URL no CDN e a extensão, **sem baixar** (não consulta o TMDB) | JSON |
| `GET /images/sizes` | o catálogo: tamanhos por tipo, formatos, limites de qualidade e exemplos de URL | JSON |

### `{endpoint}`: o nome do arquivo no TMDB

É o `poster_path`, `backdrop_path` ou `file_path` que o TMDB devolve, **sem a barra inicial**:

```
poster_path = "/kqjL17yufvn9OVLyXYpvtyrFfak.jpg"
              → GET /pt_BR/api/image/w500/kqjL17yufvn9OVLyXYpvtyrFfak.jpg
```

Regras (constraint `ImageEndpoint` e requisito de rota `RouteRequirement::PATH_SEGMENT`):
- um segmento só, sem `/`, com no máximo 500 caracteres;
- só letras, números, `_`, `-` e `.`, terminando em `.jpg`, `.jpeg`, `.png`, `.webp` ou `.gif`;
- sem `..`.

SVG fica de fora **de propósito**: a API devolve a imagem pelo próprio domínio (`format=binary`), e um SVG servido assim pode executar script.

## Os tamanhos

O catálogo único é o `ImageSize` (`src/Application/Image/Shared/ImageSize.php`), o mesmo que o `GET /images/sizes` mostra:

| Tipo de imagem | Tamanhos |
|---|---|
| `poster` | `w92`, `w154`, `w185`, `w342`, `w500`, `w780`, `original` |
| `backdrop` | `w300`, `w780`, `w1280`, `original` |
| `logo` | `w45`, `w92`, `w154`, `w185`, `w300`, `w500`, `original` |
| `profile` | `w45`, `w185`, `h632`, `original` |
| `still` | `w92`, `w185`, `w300`, `original` |

- **A rota aceita a união de todos** (`w45`, `w92`, `w154`, `w185`, `w300`, `w342`, `w500`, `w780`, `w1280`, `h632`, `original`). A API não sabe de que tipo é o arquivo; se ele não existe naquele tamanho no CDN, o TMDB responde 404, e a API também.
- **Tamanho novo:** mude o `ImageSize` (as três listas) e rode o `ImageSizeTest`, num branch `feature/` como qualquer mudança (🔀 Gitflow).
- **Tamanho fora da lista:**
  - no caminho (`/image/w999/x.jpg`), não casa com a rota: **404**;
  - no `?size=` do `/images/info`, **400** de validação.

## Os formatos de resposta (`?format=`)

| `format` | Resposta |
|---|---|
| `binary` | os **bytes** da imagem, com `Content-Type` real (detectado do conteúdo, não da extensão), `Content-Length`, `X-Content-Type-Options: nosniff` e `Cache-Control: public, max-age=86400`. Com `?cache=false`, `Cache-Control: no-cache` |
| `base64` | **JSON** pelo auto-mapping: `data` = `{endpoint, size, format, mime_type, content_length, url, base64}`, com `base64` no formato `"data:image/jpeg;base64,..."` |
| `url` | **302** para a imagem no CDN do TMDB (cabeçalho `Location`). Não baixa nada |

Formato fora da lista: **400**.

## Qualidade (`?quality=`)

- Inteiro de **1 a 100** (`ImageQuality`): recomprime a imagem com o GD antes de devolver, em `binary` e em `base64`.
- **Só JPEG.** PNG, WebP e GIF voltam como vieram.
- **Sem `?quality=`, ou com 100**, a imagem volta exatamente como o TMDB mandou.
- **Valor inválido:** fora da faixa, 400 de validação; texto (`?quality=alta`), 400 `http_error`.
- **Sem a extensão GD** (não deveria acontecer: ela está nas três imagens Docker), a imagem volta sem recompressão e um aviso vai para o log.

## Erros

| Situação | Resposta |
|---|---|
| `endpoint`, `format` ou `quality` inválidos | 400 `user_validation_error` |
| o TMDB não tem a imagem | 404 `business_logic_error` |
| o TMDB devolveu algo que não é uma imagem suportada | 502 `external_service_error` |
| o TMDB falhou ou está fora do ar | 502 ou 503 (a mesma tabela de [Filmes e Pessoas](Filmes-e-Pessoas#erros-do-tmdb)) |

No formato `binary` o erro também sai em JSON, pelo `ExceptionListener`.

## Exemplos

```bash
TOKEN='cole-o-token-aqui'

# JSON com data URI (padrão da rota com tamanho)
curl -s "http://localhost:8000/pt_BR/api/image/w500/kqjL17yufvn9OVLyXYpvtyrFfak.jpg" \
  -H "Authorization: Bearer $TOKEN"

# os bytes, recomprimidos com qualidade 60, salvos num arquivo
curl -s -o poster.jpg "http://localhost:8000/pt_BR/api/image/w500/kqjL17yufvn9OVLyXYpvtyrFfak.jpg?format=binary&quality=60" \
  -H "Authorization: Bearer $TOKEN"

# só a URL do CDN, sem baixar
curl -s "http://localhost:8000/pt_BR/api/images/info/kqjL17yufvn9OVLyXYpvtyrFfak.jpg?size=w780" \
  -H "Authorization: Bearer $TOKEN"
```

## Onde está o código

| Peça | Caminho |
|---|---|
| casos de uso | `src/Application/Image/UseCase/{Content,Info,Sizes}/` |
| catálogos e regras | `src/Application/Image/Shared/` (`ImageSize`, `ImageFormat`, `ImageQuality`, `Validation/ImageEndpoint`) |
| porta e adaptador do GD | `src/Application/Image/Port/ImageProcessorInterface.php` → `src/Infrastructure/Image/GdImageProcessor.php` |
| download no CDN | `TmdbApiService::getImage()` (a mesma porta do catálogo) |
| controllers | `src/Infrastructure/Http/Controller/Image/`. `Content` e `Original` herdam o `Shared/AbstractImageController`, que monta a resposta por formato |
| rotas | `src/Infrastructure/ApiPlatform/Image/{Content,Original,Info,Sizes}/`. A rota original reaproveita o `GetImageOutput` |
| testes | `tests/Application/Api/Image/ImageApiTest.php` e `tests/Unit/Application/Image/Shared/ImageSizeTest.php` (garante que as três listas do `ImageSize` batem) |
