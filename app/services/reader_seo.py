"""Escaped server-rendered reader landing pages and chapter text for crawlers."""
from html import escape
from app.config.settings import settings
from app.models.reader import ReaderNovel
from app.services.reader import novel_payload, chapter_payload

def render_reader(parts, db, bot_detected):
    from app.api.v1.render import _render_html
    from app.api.v1.readers_corner import _public, _chapter
    if parts == ['readers-corner']:
        rows = db.query(ReaderNovel).filter(ReaderNovel.status.in_(['published', 'coming-soon'])).order_by(ReaderNovel.created_at.desc()).limit(50).all()
        links = ''.join(f'<li><a href="/readers-corner/{escape(n.slug)}">{escape(n.published_metadata["title"])}</a></li>' for n in rows if n.published_metadata)
        return _render_html("Reader's Corner", 'Original novels and cinematic reading from OTTTracker.', None, '/readers-corner', None, bot_detected=bot_detected, body_html=f'<h1>Reader\'s Corner</h1><ul>{links}</ul>')
    novel = _public(db, parts[1]); payload = novel_payload(db, novel)
    path = f'/readers-corner/{novel.slug}'
    body = f'<h1>{escape(payload["title"])}</h1><p>{escape(payload["author"])}</p><p>{escape(payload["description"])}</p>'
    ld = {'@context':'https://schema.org','@type':'Book','name':payload['title'],'author':{'@type':'Organization','name':payload['author']},'description':payload['description'],'genre':payload['genres'],'inLanguage':'en','url':settings.SITE_URL.rstrip('/')+path}
    if len(parts)==4 and parts[2]=='read':
        from fastapi import HTTPException
        try: cid=int(parts[3])
        except ValueError: raise HTTPException(404,'Chapter not found')
        chapter=chapter_payload(db,novel,_chapter(db,novel,cid))
        text=''.join(f'<p>{escape(p["content"])}</p>' for p in chapter['passages'])
        return _render_html(chapter['title'],f"Chapter {chapter['position']} of {payload['title']}",None,f'{path}/read/{cid}',None,noindex=True,bot_detected=bot_detected,body_html=body+text)
    if len(parts)!=2:
        from fastapi import HTTPException
        raise HTTPException(404,'Reader page not found')
    body += '<h2>Contents</h2><ol>'+''.join(f'<li><a href="{path}/read/{c["id"]}">{escape(c["title"])}</a></li>' for c in payload['chapters'])+'</ol>'
    image=payload['cover_url']
    return _render_html(payload['title'],payload['description'],settings.SITE_URL.rstrip('/')+image,path,ld,bot_detected=bot_detected,body_html=body)
