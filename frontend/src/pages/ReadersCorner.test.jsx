// @vitest-environment jsdom
import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import { ReaderLibrary, ReaderNovelPage } from './ReadersCorner';
import { PassageText } from '../readers/ReaderView';
const get=vi.fn();
vi.mock('../services/api',()=>({API:'',get:(...args)=>get(...args),userGet:()=>Promise.reject(Object.assign(new Error('Unauthenticated'),{status:401})),userPost:vi.fn()}));
const novel={id:1,slug:'the-hollow-crown',title:'The Hollow Crown',author:'OTTTracker Originals',description:'Original story.',genres:['Fantasy','Horror'],status:'published',featured:true,completed:true,chapter_count:2,cover_url:'/readers/hollow-crown.svg',chapters:[{id:1,position:1,title:'Chapter One'},{id:2,position:2,title:'Chapter Two'}]};
afterEach(()=>{cleanup();get.mockReset();});
it('integrates a featured novel, search/filter requests and avoids empty dashboard categories',async()=>{
  get.mockImplementation(path=>Promise.resolve({items:path.includes('No%20match')?[]:[novel],pages:1}));
  render(<MemoryRouter><ReaderLibrary/></MemoryRouter>);
  expect(await screen.findByRole('link',{name:'Enter the story'})).toHaveAttribute('href','/readers-corner/the-hollow-crown/read/1');
  expect(screen.queryByRole('heading',{name:'Coming Soon'})).not.toBeInTheDocument();expect(screen.queryByRole('heading',{name:'Continue Reading'})).not.toBeInTheDocument();
  fireEvent.change(screen.getByRole('searchbox',{name:'Search novels'}),{target:{value:'No match'}});
  expect(await screen.findByText('No novels match your search. Try another title or genre.')).toBeInTheDocument();
  fireEvent.change(screen.getByRole('combobox',{name:'Genre'}),{target:{value:'Horror'}});
  await waitFor(()=>expect(get).toHaveBeenLastCalledWith(expect.stringContaining('genre=Horror'),{maxAge:0}));
});
it('renders a crawlable novel landing page and ordered chapter navigation',async()=>{
  get.mockResolvedValue(novel);render(<MemoryRouter initialEntries={['/readers-corner/the-hollow-crown']}><Routes><Route path='/readers-corner/:slug' element={<ReaderNovelPage/>}/></Routes></MemoryRouter>);
  expect(await screen.findByRole('heading',{name:'Table of contents'})).toBeInTheDocument();expect(screen.getByRole('link',{name:'Chapter 2 Chapter Two'})).toHaveAttribute('href','/readers-corner/the-hollow-crown/read/2');
  expect(JSON.parse(document.querySelector('script[data-page-jsonld]').textContent)['@type']).toBe('Book');
});
it('preserves emphasis and displays untrusted markup without executing HTML',()=>{
  const {container}=render(<p><PassageText text={'**Bold** and *italic* <img src=x onerror=alert(1)>'}/></p>);
  expect(container.querySelector('strong')).toHaveTextContent('Bold');expect(container.querySelector('em')).toHaveTextContent('italic');expect(container.querySelector('img')).toBeNull();expect(container.textContent).toContain('<img src=x onerror=alert(1)>');
});
