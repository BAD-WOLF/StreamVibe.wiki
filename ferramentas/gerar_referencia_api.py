#!/usr/bin/env python3
"""
Gera a página "Referência da API" da wiki a partir do documento OpenAPI que
a própria API publica (o mesmo que o Swagger mostra).

Uso, com o dev de pé (na raiz do backend e depois na raiz da wiki):

    docker compose exec -T app php bin/console api:openapi:export > /tmp/openapi.json
    python3 ferramentas/gerar_referencia_api.py /tmp/openapi.json

Escreve Referência-da-API.md na raiz da wiki (ou no caminho de --saida).
Só usa a biblioteca padrão do Python 3.

O que vem do OpenAPI: rotas, operationId, textos (em inglês, como no
Swagger), parâmetros, corpo, respostas e exemplos de erro. O que vem
daqui: os rótulos em português, a ordem das seções e o 🔓/🔒 de cada rota
(a lista PUBLIC abaixo espelha o access_control de
config/packages/security.yaml: mudou lá, mude aqui).

NOTA (nov/2026): criado junto com a wiki reescrita. Antes não havia
referência da API na wiki.
"""
import argparse
import json
import os
import re

argumentos = argparse.ArgumentParser(description="Gera a página Referência da API da wiki.")
argumentos.add_argument("openapi", help="o JSON exportado por: php bin/console api:openapi:export")
argumentos.add_argument(
    "--saida",
    default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Referência-da-API.md"),
    help="arquivo da página (padrão: Referência-da-API.md na raiz da wiki)",
)
opcoes = argumentos.parse_args()

d = json.load(open(opcoes.openapi, encoding="utf-8"))
S = d['components']['schemas']

# Espelha o access_control de config/packages/security.yaml (rotas públicas).
PUBLIC = [r'^/[a-z]{2}(_[A-Z]{2})?/api/(register|verify|resend-verification|doc)',
          r'^/[a-z]{2}(_[A-Z]{2})?/api/reset-password(/status/[^/]+|/cancel|/confirm)?$',
          r'^/[a-z]{2}(_[A-Z]{2})?/api/token/refresh$', r'^/api/login_check']
PROTECTED = r'^/[a-z]{2}(_[A-Z]{2})?/api'

def access(path):
    sample = path.replace('{_locale}', 'en')
    sample = re.sub(r'\{[^}]+\}', 'x1', sample)
    for rx in PUBLIC:
        if re.search(rx, sample):
            return 'pública'
    if re.search(PROTECTED, sample):
        return 'JWT'
    return 'pública'

def resolve(s):
    while isinstance(s, dict) and '$ref' in s:
        s = S[s['$ref'].split('/')[-1]]
    if isinstance(s, dict) and ('anyOf' in s or 'oneOf' in s):
        opts = [o for o in s.get('anyOf', []) + s.get('oneOf', []) if o.get('type') != 'null']
        if opts:
            return resolve(opts[0])
    return s

def types(s):
    t = s.get('type')
    return [x for x in (t if isinstance(t, list) else [t]) if x]

def skeleton(s, depth=0):
    s = resolve(s)
    if 'example' in s and not isinstance(s.get('example'), (dict, list)):
        return s['example']
    t = [x for x in types(s) if x != 'null']
    t = t[0] if t else ('object' if 'properties' in s else None)
    if t == 'object':
        props = s.get('properties')
        if not props:
            return {}
        return {k: skeleton(v, depth + 1) for k, v in props.items()}
    if t == 'array':
        it = s.get('items', {})
        return [skeleton(it, depth + 1)] if it else []
    if t == 'integer':
        return 0
    if t == 'number':
        return 0.0
    if t == 'boolean':
        return True
    if t == 'string':
        f = s.get('format')
        return {'date-time': '2026-01-01T00:00:00+00:00', 'email': 'user@example.com', 'uri': 'https://...'}.get(f, 'string')
    return None

def rules(s):
    s = resolve(s)
    out = []
    for k, label in [('minLength', 'mín. {} caracteres'), ('maxLength', 'máx. {} caracteres'), ('minimum', 'mín. {}'),
                     ('maximum', 'máx. {}'), ('pattern', 'regex `{}`'), ('format', 'formato {}'), ('default', 'padrão `{}`')]:
        if k in s:
            v = s[k]
            if k == 'default':
                v = json.dumps(v)
            out.append(label.format(v))
    if 'enum' in s:
        out.append('um de: ' + ', '.join(f'`{x}`' for x in s['enum']))
    if 'example' in s and not isinstance(s['example'], (dict, list)):
        out.append(f'ex.: `{s["example"]}`')
    return '; '.join(out)

def esc(text):
    return (text or '').replace('|', '\\|').replace('\n', ' ').strip()

TAG_PT = {'Authentication': 'Conta: cadastro, verificação de email e troca de senha', 'Movies': 'Filmes',
          'People': 'Pessoas', 'Images': 'Imagens', 'Login Check': 'Login'}
ORDER = ['Login Check', 'Authentication', 'Movies', 'People', 'Images']
ops = []
for path, item in d['paths'].items():
    for method, op in item.items():
        if method in ('get', 'post', 'put', 'patch', 'delete'):
            ops.append((ORDER.index(op.get('tags', ['?'])[0]) if op.get('tags', ['?'])[0] in ORDER else 99, path, method, op))
ops.sort(key=lambda x: (x[0], x[1], x[2]))

lines = []
w = lines.append
w('Todos os endpoints da API, gerados do documento OpenAPI que a própria aplicação publica, o mesmo que o Swagger mostra. Os textos de resumo e descrição vêm do Swagger, em inglês, para ficarem idênticos ao contrato.')
w('')
w('> [!NOTE]')
w('> Esta página é **gerada** por `ferramentas/gerar_referencia_api.py` (na wiki). Não a edite à mão: mude a EntryPoint no backend e gere a página de novo (veja [Como Criar um Endpoint](Como-Criar-um-Endpoint#9-atualize-a-wiki)).')
w('')
w('> [!TIP]')
w('> Com o ambiente de dev de pé, o Swagger interativo fica em <http://localhost:8000/pt_BR/api/docs>, onde dá para chamar cada rota. Para rotas com 🔒, faça o login em `POST /api/login_check`, clique em **Authorize** e cole `Bearer <token>`.')
w('')
w('## Regras que valem para todas as rotas')
w('')
w('- **Prefixo:** `/{_locale}/api/...`, com `_locale` = `en`, `pt_BR` ou `es`. Qualquer outro valor dá 404. A exceção é o login, em `/api/login_check`, sem locale.')
w('- **Autenticação:** 🔓 = pública; 🔒 = exige `Authorization: Bearer <JWT>`. Detalhes em [Autenticação e Segurança](Autenticação-e-Segurança).')
w('- **Sucesso:** `{"success": true, "data": {...}, "message": "..."}`. Veja [Auto-Mapping](Auto-Mapping).')
w('- **Erro:** `{"success": false, "error": {"type": "...", "message": "...", "errors": [...], "action_required": "..."}}`. `errors` só aparece em erros de validação e `action_required` só quando o cliente tem um próximo passo. Lista completa de `type` em [Tratamento de Erros](Tratamento-de-Erros).')
w('- **Todas as rotas 🔒** também podem responder **401** (`JWT Token not found`, `Expired JWT Token` ou `Invalid JWT Token`, no formato do Lexik: `{"code": 401, "message": "..."}`).')
w('- Os exemplos de resposta mostram a **forma** do JSON: `"string"`, `0` e `true` são só o tipo, não valores reais.')
w('')
w('## Índice')
w('')
current = None
for _, path, method, op in ops:
    tag = op.get('tags', ['?'])[0]
    if tag != current:
        current = tag
        w(f'- **{TAG_PT.get(tag, tag)}**')
    anchor = re.sub(r'[^a-z0-9 _-]', '', f'{method} {path}'.lower()).replace(' ', '-')
    w(f'  - [`{method.upper()} {path}`](#{anchor}) — {esc(op.get("summary"))}')
w('  - [`POST /{_locale}/api/token/refresh`](#post-_localeapitokenrefresh) — renova o JWT (fora do Swagger)')
w('')

current = None
for _, path, method, op in ops:
    tag = op.get('tags', ['?'])[0]
    if tag != current:
        current = tag
        w(f'## {TAG_PT.get(tag, tag)}')
        w('')
    acc = access(path)
    icon = '🔓 pública' if acc == 'pública' else '🔒 JWT'
    w(f'### `{method.upper()} {path}`')
    w('')
    w(f'**{esc(op.get("summary"))}** · operationId `{op.get("operationId")}` · {icon}')
    w('')
    desc = esc(op.get('description'))
    if desc and desc != esc(op.get('summary')):
        w(desc)
        w('')
    params = [p for p in op.get('parameters', []) if p.get('name') != '_locale']
    if params:
        w('| Parâmetro | Onde | Obrigatório | Tipo e regras | Descrição |')
        w('|---|---|---|---|---|')
        for p in params:
            sch = p.get('schema', {})
            t = '/'.join(types(resolve(sch))) or '?'
            r = rules(sch)
            w(f'| `{p["name"]}` | {"caminho" if p["in"] == "path" else "query"} | {"sim" if p.get("required") else "não"} | {esc(t + ("; " + r if r else ""))} | {esc(p.get("description"))} |')
        w('')
    body = op.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema')
    if body:
        bs = resolve(body)
        req = set(bs.get('required', []))
        w('Corpo (JSON):')
        w('')
        w('| Campo | Tipo | Obrigatório | Regras |')
        w('|---|---|---|---|')
        for k, v in (bs.get('properties') or {}).items():
            t = '/'.join(types(resolve(v))) or '?'
            extra = rules(v)
            if path.endswith('/register') and k == 'agreeTerms':
                extra = (extra + '; ' if extra else '') + 'precisa ser `true`'
            w(f'| `{k}` | {t} | {"sim" if k in req else "não"} | {esc(extra)} |')
        w('')
    for st, resp in sorted(op.get('responses', {}).items()):
        if not st.startswith('2'):
            continue
        sch = resp.get('content', {}).get('application/json', {}).get('schema')
        w(f'Resposta **{st}** — {esc(resp.get("description"))}')
        w('')
        if sch:
            w('```json')
            w(json.dumps(skeleton(sch), indent=2, ensure_ascii=False))
            w('```')
            w('')
    errs = [(st, r) for st, r in sorted(op.get('responses', {}).items()) if not st.startswith('2')]
    if errs:
        w('Outras respostas:')
        w('')
        w('| Status | `type` | Quando |')
        w('|---|---|---|')
        for st, r in errs:
            sch = r.get('content', {}).get('application/json', {}).get('schema', {})
            et = (((sch.get('properties') or {}).get('error') or {}).get('properties') or {}).get('type', {}).get('example')
            if et is None and st == '401':
                et = '(formato do Lexik)'
            w(f'| {st} | {"`" + et + "`" if et and not et.startswith("(") else (et or "")} | {esc(r.get("description"))} |')
        w('')
    w('[↑ índice](#índice)')
    w('')

# Refresh token (not in the OpenAPI document)
w('## Renovação do token (fora do Swagger)')
w('')
w('### `POST /{_locale}/api/token/refresh`')
w('')
w('**Troca o refresh token por um JWT novo** · 🔓 pública (quem chama está com o JWT vencido)')
w('')
w('Atendida pelo GesdinetJWTRefreshTokenBundle (sem controller da aplicação), por isso não aparece no Swagger.')
w('')
w('Corpo (JSON):')
w('')
w('| Campo | Tipo | Obrigatório | Regras |')
w('|---|---|---|---|')
w('| `refresh_token` | string | sim | o `refresh_token` recebido no login |')
w('')
w('Resposta **200**:')
w('')
w('```json')
w(json.dumps({'token': 'string', 'refresh_token': 'string'}, indent=2))
w('```')
w('')
w('| Erro | Formato | Quando |')
w('|---|---|---|')
w('| 401 | `{"code": 401, "message": "..."}` | refresh token inexistente, vencido ou revogado (a troca de senha revoga todos os do usuário) |')
w('')
w('[↑ índice](#índice)')
w('')
open(opcoes.saida, 'w', encoding='utf-8').write('\n'.join(lines))
print(f'{opcoes.saida}: {len(lines)} linhas, {len(ops)} operações')
