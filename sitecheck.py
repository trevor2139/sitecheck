import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from urllib.request import urlopen, url2pathname
from urllib.error import HTTPError


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ''
        self.in_title = self.lang = False
        self.ids = set()
        self.links = []
        self.issues = []
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if tag == 'title':
            self.in_title = True
        if tag == 'html':
            self.lang = bool((a.get('lang') or '').strip())
        if a.get('id'):
            if a['id'] in self.ids:
                self.issues.append((line, 'Duplicate id ' + a['id']))
            self.ids.add(a['id'])
        if tag == 'img' and 'alt' not in a:
            self.issues.append((line, 'Missing image alt attribute'))
        if tag in ('h1','h2','h3','h4','h5','h6'):
            level = int(tag[1])
            if level > self.depth + 1:
                self.issues.append((line, 'Skipped heading level at ' + tag))
            self.depth = level
        if tag == 'a' and a.get('href'):
            self.links.append((line, a['href'].strip()))

    def handle_data(self, data):
        if self.in_title:
            self.title += data

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False


def probe(url):
    try:
        if urlsplit(url).scheme == 'file':
            return '' if Path(url2pathname(urlsplit(url).path)).exists() else 'Missing file'
        with urlopen(url, timeout=5):
            return ''
    except HTTPError as exc:
        return ('Broken' if exc.code in (404, 410) else 'Verify') + f' HTTP {exc.code}'
    except (OSError, ValueError) as exc:
        return f'Unverified ({exc})'


def audit(html, base, check=probe):
    page = Page()
    page.feed(html)
    page.close()
    if not page.title.strip():
        page.issues.append((1, 'Missing page title'))
    if not page.lang:
        page.issues.append((1, 'Missing document language'))
    seen = {}
    for line, href in page.links:
        if href.startswith('#'):
            if len(href) > 1 and unquote(href[1:]) not in page.ids:
                page.issues.append((line, 'Missing target ' + href))
            continue
        try:
            url = urljoin(base, href).split('#')[0]
            scheme = urlsplit(url).scheme
            if scheme not in ('http','https') and not (
                    scheme == 'file' and base.startswith('file:')):
                continue
            if url not in seen:
                seen[url] = check(url)
            if seen[url]:
                page.issues.append((line, seen[url] + ' · ' + href))
        except ValueError:
            page.issues.append((line, 'Invalid URL ' + href))
    return sorted(page.issues)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Check one trusted HTML page')
    parser.add_argument('source')
    src = parser.parse_args().source
    try:
        if src.startswith(('http://','https://')):
            with urlopen(src, timeout=8) as response:
                base = response.url
                html = response.read().decode(response.headers.get_content_charset() or 'utf8')
        else:
            base = Path(src).resolve().as_uri()
            html = Path(src).read_text(encoding='utf8')
        issues = audit(html, base)
    except (OSError, ValueError, LookupError) as exc:
        parser.error(str(exc))
    print(f'SiteCheck | {src} | {len(issues)} findings')
    for line, note in issues:
        print(f'  L{line:<4} {note}')
    raise SystemExit(int(bool(issues)))
