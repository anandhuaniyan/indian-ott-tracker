import React, { useEffect, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import Seo from "../components/Seo";
import { get } from "../services/api";
import { useReaderAccount } from "../readers/useReaderAccount";
import ReaderView from "../readers/ReaderView";
import "../readers/readers.css";

function useResource(path,keepPrevious=false) {
  const [result,setResult]=useState({});
  useEffect(()=>{let active=true;setResult(previous=>keepPrevious?{...previous,loading:true}:{});get(path,{maxAge:0}).then(data=>active&&setResult({data,loading:false})).catch(error=>active&&setResult({error:error.message}));return()=>{active=false;};},[path,keepPrevious]);
  return result;
}
const Loading=({error})=><main className="reader-library"><h1>{error||'Opening the library…'}</h1><Link to="/readers-corner">Reader's Corner</Link></main>;
function readingLink(novel,progress) {
  const resume=progress&&novel.chapters.find(c=>c.id===progress.chapter_id);
  return resume?`/readers-corner/${novel.slug}/read/${resume.id}?passage=${encodeURIComponent(progress.passage_id)}`:novel.chapters.length?`/readers-corner/${novel.slug}/read/${novel.chapters[0].id}`:`/readers-corner/${novel.slug}`;
}
function NovelCard({novel,progress}) {
  return <article className="reader-card"><Link to={`/readers-corner/${novel.slug}`}><img src={novel.cover_url} alt={`${novel.title} cover`} loading="lazy" width="360" height="540"/></Link><div><p className="reader-eyebrow">{novel.genres.join(' · ')}</p><h3><Link to={`/readers-corner/${novel.slug}`}>{novel.title}</Link></h3><p className="reader-author">{novel.author}</p><p>{novel.description}</p><p>{novel.chapter_count} chapters · {novel.status==='coming-soon'?'Coming soon':novel.completed?'Complete':'Ongoing'}</p><label>Reading progress <progress value={progress?.percent||0} max="100"/>{Math.round(progress?.percent||0)}%</label><Link className="reader-button" to={readingLink(novel,progress)}>{novel.status==='coming-soon'?'View story':progress?'Continue Reading':'Start Reading'}</Link></div></article>;
}
export function ReaderLibrary() {
  const [query,setQuery]=useState(''),[debounced,setDebounced]=useState(''),[genre,setGenre]=useState(''),[page,setPage]=useState(1);
  const account=useReaderAccount();
  useEffect(()=>{const timer=setTimeout(()=>{setDebounced(query);setPage(1);},250);return()=>clearTimeout(timer);},[query]);
  const {data,error}=useResource(`/api/v1/readers-corner?q=${encodeURIComponent(debounced)}&genre=${encodeURIComponent(genre)}&page=${page}`);
  const items=data?.items||[],progressFor=n=>account.state.progress.find(p=>p.novel_id===n.id);
  const featured=items.find(n=>n.featured&&n.status==='published'),continuing=items.filter(n=>progressFor(n));
  const section=(title,records)=>records.length?<section className="reader-shelf" key={title}><h2>{title}</h2><div className="reader-card-grid">{records.map(n=><NovelCard key={n.id} novel={n} progress={progressFor(n)}/>)}</div></section>:null;
  const groups=items.length>=3&&!query&&!genre&&page===1?[['Horror',items.filter(n=>n.genres.includes('Horror'))],['Fantasy',items.filter(n=>n.genres.includes('Fantasy'))],['Mystery',items.filter(n=>n.genres.includes('Mystery'))],['Thriller',items.filter(n=>n.genres.includes('Thriller'))],['Popular Stories',items.filter(n=>n.reader_count>0).sort((a,b)=>b.reader_count-a.reader_count)],['Completed Novels',items.filter(n=>n.completed)],['Coming Soon',items.filter(n=>n.status==='coming-soon')]]:[];
  return <main className="reader-library"><Seo title="Reader's Corner" description="Original novels, immersive worlds and reading at your own pace. Explore OTTTracker's cinematic reading library." canonicalPath="/readers-corner"/><p className="reader-eyebrow">OTTTracker Originals</p><h1>Reader's Corner</h1><p className="reader-intro">A quiet place for extraordinary worlds.</p>
    <div className="reader-library-filters"><label>Search novels<input type="search" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Title, author or story…"/></label><label>Genre<select value={genre} onChange={e=>{setGenre(e.target.value);setPage(1);}}><option value="">All genres</option>{['Horror','Fantasy','Mystery','Thriller'].map(g=><option key={g}>{g}</option>)}</select></label></div>
    {error&&<p role="alert">{error}</p>}{!data&&!error&&<p role="status">Loading novels…</p>}
    {featured&&!query&&!genre&&page===1&&<section className="reader-featured"><div><p className="reader-eyebrow">Featured novel · {featured.chapter_count} chapters</p><h2>{featured.title}</h2><p className="reader-author">{featured.author}</p><p>{featured.description}</p><p>{featured.genres.join(" · ")} · {featured.completed?"Complete":"Ongoing"}</p><label>Reading progress <progress value={progressFor(featured)?.percent||0} max="100"/>{Math.round(progressFor(featured)?.percent||0)}%</label><div className="reader-actions"><Link className="reader-button" to={readingLink(featured,progressFor(featured))}>{progressFor(featured)?'Continue Reading':'Enter the story'}</Link><Link to={`/readers-corner/${featured.slug}`}>Explore the book</Link></div></div><img src={featured.cover_url} alt={`${featured.title} cover`} width="360" height="540"/></section>}
    {section('Continue Reading',continuing)}{(items.length>1||!featured||query||genre||page>1)&&section(query||genre?'Search results':'Recently Added',items)}{groups.map(([title,records])=>section(title,records))}
    {!!data&&!items.length&&<p>No novels match your search. Try another title or genre.</p>}
    {data?.pages>1&&<nav aria-label="Library pages"><button disabled={page===1} onClick={()=>setPage(p=>p-1)}>Previous</button><span>Page {page} of {data.pages}</span><button disabled={page===data.pages} onClick={()=>setPage(p=>p+1)}>Next</button></nav>}
  </main>;
}
export function ReaderNovelPage() {
  const {slug}=useParams(),{data:novel,error}=useResource(`/api/v1/readers-corner/novels/${slug}`),account=useReaderAccount();
  if(!novel)return <Loading error={error}/>;
  const progress=account.state.progress.find(p=>p.novel_id===novel.id);
  const ld={'@context':'https://schema.org','@type':'Book',name:novel.title,author:{'@type':'Organization',name:novel.author},description:novel.description,genre:novel.genres,inLanguage:'en',url:`https://otttracker.in/readers-corner/${novel.slug}`};
  return <main className="reader-library"><Seo title={`${novel.title} — Reader's Corner`} description={novel.description} image={novel.cover_url} jsonLd={ld}/><Link to="/readers-corner">← All novels</Link><section className="reader-featured"><div><p className="reader-eyebrow">{novel.genres.join(' · ')}</p><h1>{novel.title}</h1><p>{novel.author}</p><p>{novel.description}</p><p>{novel.chapter_count} chapters · {novel.completed?'Complete':'Ongoing'}</p><p className="reader-content-note">Dark fantasy and supernatural horror. You control sound, movement and intensity; plain reading is always available.</p>{novel.chapters.length>0&&<Link className="reader-button" to={readingLink(novel,progress)}>{progress?'Continue Reading':'Start Reading'}</Link>}</div><img src={novel.cover_url} alt={`${novel.title} cover`} width="360" height="540"/></section><section className="reader-shelf"><h2>Table of contents</h2><ol className="reader-chapter-list">{novel.chapters.map(c=><li key={c.id}><Link to={`/readers-corner/${novel.slug}/read/${c.id}`}><span>Chapter {c.position}</span>{c.title}</Link></li>)}</ol></section></main>;
}
export function ReaderChapterPage() {
  const {slug,chapterId}=useParams(),[params]=useSearchParams();
  const {data:novel,error:novelError}=useResource(`/api/v1/readers-corner/novels/${slug}`),{data:chapter,error:chapterError,loading}=useResource(`/api/v1/readers-corner/novels/${slug}/chapters/${chapterId}`,true),account=useReaderAccount();
  if(!novel||!chapter)return <Loading error={novelError||chapterError}/>;
  const chapterLoading=loading||String(chapter.id)!==chapterId;
  return <><Seo title={`${chapter.title} — ${novel.title}`} description={`Read chapter ${chapter.position} of ${novel.title} in Reader's Corner.`} noindex/>{chapterLoading&&<p role="status">Opening chapter…</p>}<ReaderView key={slug} novel={novel} chapter={chapter} account={account} restoreId={params.get('passage')} chapterLoading={chapterLoading}/></>;
}
