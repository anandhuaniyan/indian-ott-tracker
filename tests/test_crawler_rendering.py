"""Crawler responses must contain visible content and respect publication gates."""
import pytest
from app.api.v1.render import _render_html
from app.api.v1.render import _credit_links, _filmography_html
from test_seo import client

BOT = {"User-Agent": "Googlebot"}

CRAWLER_AGENTS = [
    BOT['User-Agent'],
    'Mozilla/5.0 (compatible; Google-InspectionTool/1.0)',
    'Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/153.0.0.0 Mobile Safari/537.36 (compatible; Google-InspectionTool/1.0)',
]


@pytest.mark.parametrize('agent', CRAWLER_AGENTS)
@pytest.mark.parametrize('query_transport', ['forwarded', 'direct'])
def test_query_variations_keep_spa_exclusion_and_clean_canonical(client, agent, query_transport):
    headers = {'User-Agent': agent}
    endpoint = '/_render'
    if query_transport == 'forwarded':
        headers['X-OTT-Original-Query'] = 'view_mode=section_listing&section=recent-ott&sort=ott-release'
    else:
        endpoint += '?page=2'
    response = client.post(endpoint, data={'path': '/discover'}, headers=headers)
    assert response.status_code == 200
    assert 'name="robots" content="noindex,follow"' in response.text
    assert 'href="https://otttracker.in/discover"' in response.text
    base = client.post('/_render', data={'path': '/discover'}, headers={'User-Agent': agent})
    assert 'name="robots" content="index,follow"' in base.text


def test_nginx_forwards_query_separately_from_canonical_path():
    from pathlib import Path
    nginx = (Path(__file__).resolve().parents[1] / 'frontend/nginx.conf').read_text()
    assert 'proxy_set_header X-OTT-Original-Query $args;' in nginx
    assert 'proxy_set_body "path=$uri";' in nginx


@pytest.mark.parametrize('agent', CRAWLER_AGENTS)
def test_google_crawlers_preserve_content_and_indexability(client, agent):
    from pathlib import Path
    import re
    # Both routing layers must recognize the same official crawler agents.
    nginx = (Path(__file__).resolve().parents[1] / 'frontend/nginx.conf').read_text()
    pattern = re.search(r'~\*(\([^\n]+\)) 1;', nginx).group(1)
    assert re.search(pattern, agent, re.I)
    for path, expected in [('/about', 'index,follow'), ('/movies/1', 'index,follow'),
                           ('/people/1', 'index,follow'), ('/people/4', 'noindex,follow')]:
        response = client.post('/_render', data={'path': path}, headers={'User-Agent': agent})
        assert response.status_code == 200
        assert f'content="{expected}"' in response.text
        assert '<main><h1>' in response.text
        assert f'href="https://otttracker.in{path}"' in response.text
        if path == '/people/1':
            assert '<a href="/movies/1">Film 1</a>' in response.text


def test_credit_links_and_filmography_render_only_existing_facts():
    cast = _credit_links('Cast', [{'person_id': 7, 'name': '<Actor>'}])
    assert '<a href="/people/7">&lt;Actor&gt;</a>' in cast
    films = _filmography_html([{'movie': {'id': 9, 'title': '<Film>', 'release_date': '2011-03-06'}, 'job': 'Writer & Director'}])
    assert '<a href="/movies/9">&lt;Film&gt;</a>' in films
    assert '2011' in films and 'Writer &amp; Director' in films
    sparse = _filmography_html([{'movie': {'id': 10, 'title': 'Sparse film'}}])
    assert '<a href="/movies/10">Sparse film</a></li>' in sparse
    assert 'None' not in sparse


def test_movie_existing_language_genres_and_credit_links(client, monkeypatch):
    monkeypatch.setattr('app.api.v1.public.movie_detail', lambda *_a, **_kw: {
        'movie': {'title': 'Existing film', 'overview': None, 'original_language_name': 'Spanish', 'genres': ['Drama', 'Science & Fiction']},
        'cast': [{'person_id': 12, 'name': 'Existing actor'}],
        'crew_by_role': {'director': [{'person_id': 13, 'name': 'Existing director'}]},
    })
    response = render(client, '/movies/1')
    assert response.status_code == 200
    assert '<p>Original language: Spanish</p>' in response.text
    assert '<p>Genres: Drama, Science &amp; Fiction</p>' in response.text
    assert '/people/12' in response.text and '/people/13' in response.text


def render(client, path):
    return client.post('/_render', data={'path': path}, headers=BOT)


@pytest.mark.parametrize('path', ['/about', '/privacy', '/terms', '/cookies', '/contact', '/methodology', '/editorial-policy', '/sources', '/corrections', '/updates'])
def test_public_information_pages_have_visible_body(client, path):
    response = render(client, path)
    assert response.status_code == 200
    assert '<main><h1>' in response.text
    assert '<p>' in response.text
    assert 'index,follow' in response.text


def test_person_filmography_is_crawlable(client):
    response = render(client, '/people/1')
    assert response.status_code == 200
    assert '<a href="/movies/1">Film 1</a>' in response.text
    assert '<a href="/movies/2">Film 2</a>' in response.text


def test_intentional_person_noindex_is_preserved(client):
    assert 'noindex,follow' in render(client, '/people/4').text


def test_missing_movie_and_article_return_real_404(client):
    assert render(client, '/movies/99999').status_code == 404
    assert render(client, '/updates/missing').status_code == 404


def test_visible_content_escapes_markup():
    response = _render_html('<script>alert(1)</script>', '<img src=x onerror=alert(1)>', None, '/', None, bot_detected=True)
    assert '<script>alert(1)</script>' not in response
    assert '<img src=x' not in response
    assert '&lt;script&gt;' in response

@pytest.mark.parametrize('published_at', ['2026-09-20T10:00:00+00:00', None])
def test_movie_trailer_serialized_date_does_not_raise(client, monkeypatch, published_at):
    monkeypatch.setattr('app.api.v1.public.movie_detail', lambda *_args, **_kwargs: {
        'movie': {'title': 'Film with trailer', 'overview': 'A visible movie overview.'},
        'trailer': {'video_key': 'abcdefghijk', 'published_at': published_at},
    })
    response = render(client, '/movies/1')
    assert response.status_code == 200
    assert '<p>A visible movie overview.</p>' in response.text
    if published_at:
        assert '"uploadDate": "2026-09-20"' in response.text


def test_article_publication_and_sitemap_gate(client):
    from datetime import datetime
    from app.database.connection import get_db
    from app.main import app
    from app.models.editorial import EditorialArticle
    session = next(app.dependency_overrides[get_db]())
    for slug, published, indexable in [('ready', True, True), ('unpublished', False, True), ('private-index', True, False)]:
        session.add(EditorialArticle(slug=slug, title='Reviewed update', summary='A reviewed release update.',
                    body='First paragraph.\n\n<script>not executable</script>', status='PUBLISHED',
                    reviewed_at=datetime(2026, 9, 20), published_at=datetime(2026, 9, 20) if published else None,
                    is_indexable=indexable))
    session.commit()
    sitemap = client.get('/sitemap-updates.xml').text
    assert '/updates/ready' in sitemap
    assert '/updates/unpublished' not in sitemap
    assert '/updates/private-index' not in sitemap
    assert render(client, '/updates/unpublished').status_code == 404
    response = render(client, '/updates/ready')
    assert response.status_code == 200
    assert '<p>First paragraph.</p>' in response.text
    assert '<script>not executable</script>' not in response.text
    assert 'noindex,follow' in render(client, '/updates/private-index').text
