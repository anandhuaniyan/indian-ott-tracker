// @vitest-environment jsdom
import React from 'react';
import {afterEach,expect,it} from 'vitest';
import {render,cleanup} from '@testing-library/react';
import {ChessPiece} from './ChessArt';
afterEach(cleanup);
it.each([..."KQRBNPkqrbnp"])('renders local tournament vector %s with independent material gradients',piece=>{
 const {container}=render(<><ChessPiece piece={piece}/><ChessPiece piece={piece}/></>);
 const art=container.querySelector('svg');expect(art).toHaveAttribute('data-piece',piece);
 expect(art).toHaveAttribute('viewBox','0 0 80 100');expect(art).toHaveAttribute('aria-hidden','true');
 expect(art).toHaveAttribute('data-material',piece===piece.toUpperCase()?'ivory':'charcoal');
 expect(art.querySelectorAll('path').length).toBeGreaterThan(3);
 expect(container.querySelector('image,use,text,foreignObject,filter')).toBeNull();
 const ids=[...container.querySelectorAll('[id]')].map(e=>e.id);expect(new Set(ids).size).toBe(ids.length);
 for(const e of container.querySelectorAll('[fill^="url"]'))expect(ids).toContain(e.getAttribute('fill').slice(5,-1));
});
