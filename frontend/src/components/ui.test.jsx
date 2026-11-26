// @vitest-environment jsdom
import React from 'react';
import { render, screen, fireEvent, cleanup } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it } from 'vitest';
import { Card } from './ui';
afterEach(cleanup);
const renderCard = movie => render(<MemoryRouter><Card movie={{id: 1, title: 'Film', ...movie}} /></MemoryRouter>);

it.each(['/media/posters/movie.jpg', '/storage/poster.jpg', '/tmdb.jpg', 'https://example.com/poster.jpg'])('uses stored artwork %s and actual metadata', poster_path => {
  renderCard({poster_path, release_date:'2026-10-14', rating:8.1});
  expect(screen.getByRole('img')).toHaveAttribute('src', poster_path === '/tmdb.jpg' ? 'https://image.tmdb.org/t/p/w500/tmdb.jpg' : poster_path);
  expect(screen.getByText('2026-10-14')).toHaveAttribute('datetime','2026-10-14');
  expect(screen.getByText('IMDb ★ 8.1')).toBeInTheDocument();
});
it('retains honest absent and pending metadata; failed artwork falls back safely', () => {
  const view = renderCard({poster_path:'/bad.jpg', rating:null});
  fireEvent.error(screen.getByRole('img'));
  expect(screen.getByRole('img')).toHaveAttribute('src','/placeholder.svg');
  fireEvent.error(screen.getByRole('img'));
  expect(screen.getByText('Release date unavailable')).toBeInTheDocument();
  expect(screen.getByText('IMDb rating unavailable')).toBeInTheDocument();
  view.unmount();
  renderCard({rating_status:'pending'});
  expect(screen.getByText('IMDb rating pending')).toBeInTheDocument();
});
it('keeps confirmed OTT dates and platform and otherwise uses theatrical date', () => {
  const view = renderCard({ott_release_date:'2026-11-01', ott_platform:'Netflix', release_date:'2026-10-01'});
  expect(screen.getByText('2026-11-01')).toBeInTheDocument();
  expect(screen.getByText('Netflix · OTT')).toBeInTheDocument();
  view.unmount();
  renderCard({theatrical_release_date:'2026-10-02', release_date:'2026-10-01'});
  expect(screen.getByText('2026-10-02')).toBeInTheDocument();
});
