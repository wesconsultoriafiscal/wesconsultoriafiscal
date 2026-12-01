#!/usr/bin/env python3
"""Atualiza o índice público da Reforma Tributária da Receita Federal.
Sem dependências externas, sem IA e sem republicar artigos completos.
Preserva os dados anteriores caso o feed oficial esteja indisponível.
"""
import datetime as dt
import email.utils
import html
import json
import pathlib
import re
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parents[1]
DEST = BASE / 'dados' / 'reforma-receita.json'
FEED = 'https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo/ultimas-noticias/noticias/RSS'
ATOM_NS = '{http://www.w3.org/2005/Atom}'


def cleaned(value):
    value = re.sub(r'<[^>]+>', ' ', value or '')
    value = html.unescape(value)
    return re.sub(r'\s+', ' ', value).strip()


def valid_url(link):
    parsed = urllib.parse.urlparse(link or '')
    return parsed.scheme == 'https' and parsed.hostname in {'www.gov.br', 'gov.br'} and '/receitafederal/' in parsed.path


def date_iso(value):
    if not value:
        return ''
    try:
        d = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            d = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
        except ValueError:
            return ''
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.date().isoformat()


def topic(title):
    t = title.lower()
    if any(x in t for x in ['simples nacional', 'pgdas', 'mei']): return 'Simples Nacional'
    if any(x in t for x in ['nota fiscal', 'documento fiscal', 'nfs-e', 'nf-e', 'dere']): return 'Documentos fiscais'
    if any(x in t for x in ['apuração', 'apuracao', 'rad', 'split payment', 'api']): return 'Apuração e tecnologia'
    if any(x in t for x in ['decreto', 'regulamento', 'resolução', 'resolucao', 'lei complementar']): return 'Legislação'
    return 'Reforma Tributária'


def parse_feed(data):
    root = ET.fromstring(data)
    items = []
    # RSS 2.0 (Plone pode entregar RSS ou Atom)
    for n in root.findall('.//item'):
        title = cleaned(n.findtext('title'))
        link = (n.findtext('link') or '').strip()
        description = cleaned(n.findtext('description') or '')[:390]
        published = date_iso(n.findtext('pubDate') or n.findtext('{http://purl.org/dc/elements/1.1/}date'))
        items.append((title, link, description, published))
    # Atom
    for n in root.findall(f'.//{ATOM_NS}entry'):
        title = cleaned(n.findtext(f'{ATOM_NS}title'))
        candidates = n.findall(f'{ATOM_NS}link')
        link = next((e.get('href', '') for e in candidates if e.get('rel') in (None, 'alternate')), '')
        description = cleaned(n.findtext(f'{ATOM_NS}summary') or n.findtext(f'{ATOM_NS}content') or '')[:390]
        published = date_iso(n.findtext(f'{ATOM_NS}published') or n.findtext(f'{ATOM_NS}updated'))
        items.append((title, link, description, published))
    normalized = []
    for title, link, summary, date in items:
        if title and valid_url(link):
            normalized.append({'titulo': title, 'data': date, 'resumo': summary, 'url': link, 'categoria': topic(title), 'fonte': 'Receita Federal'})
    return normalized


def main():
    old = {'noticias': []}
    if DEST.exists():
        try: old = json.loads(DEST.read_text(encoding='utf-8'))
        except (ValueError, OSError): pass
    req = urllib.request.Request(FEED, headers={'User-Agent': 'WS-Portal-Fiscal/1.0 (agregador com link para fonte oficial)', 'Accept': 'application/atom+xml, application/rss+xml, application/xml, text/xml'})
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            new = parse_feed(resp.read(3_000_000))
        if not new:
            raise ValueError('Feed vazio ou sem links oficiais')
    except Exception as exc:
        print(f'Feed indisponível: {exc}; base anterior preservada')
        return
    combined = {x['url']: x for x in old.get('noticias', []) if valid_url(x.get('url'))}
    for item in new:
        combined[item['url']] = item
    sorted_items = sorted(combined.values(), key=lambda x: (x.get('data', ''), x.get('titulo', '')), reverse=True)[:300]
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    DEST.parent.mkdir(exist_ok=True)
    DEST.write_text(json.dumps({'atualizado_em': now, 'feed': FEED, 'noticias': sorted_items}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'{len(new)} notícias obtidas do feed; {len(sorted_items)} no índice')

if __name__ == '__main__': main()
