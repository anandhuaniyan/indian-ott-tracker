// @vitest-environment jsdom
import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import WatchlistPage, { WatchlistControl, ProgressControls } from './Account';

const response = (body, status = 200) => ({
  ok: status < 400,
  status,
  json: async () => body,
});

const sampleSummary = {
  id: 101,
  kind: 'series',
  name: 'Sacred Games',
  original_name: 'Sacred Games',
  canonical_path: '/series/101',
  original_language: 'hi',
  status: 'Ended',
  poster_path: '/sacred_games.jpg',
  air_date: { value: '2018-07-06', precision: 'DAY' },
  classification: { anime: 'NOT_ANIME', distribution: [] },
};

describe('Account & Watchlist Features', () => {
  beforeEach(() => {
    vi.stubEnv('VITE_ENABLE_TV', 'true');
    vi.stubEnv('VITE_ENABLE_TV_ACCOUNT', 'true');
    localStorage.clear();
  });

  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it('renders guest sign in prompt cleanly with return link when unauthenticated', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => response({ detail: 'Not authenticated' }, 401)));

    render(
      <MemoryRouter initialEntries={['/series/101']}>
        <WatchlistControl seriesId={101} />
      </MemoryRouter>
    );

    expect(await screen.findByRole('region', { name: 'Sign in required' })).toBeInTheDocument();
    expect(screen.getByText('Track your series, watchlist & viewing progress')).toBeInTheDocument();
    const link = screen.getByRole('link', { name: 'Sign in to manage your series' });
    expect(link).toHaveAttribute('href', '/login?returnTo=%2Fseries%2F101');
  });

  it('renders watchlist controls and release notification toggle for authenticated user', async () => {
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      if (url.includes('/me/series/watchlist')) {
        return response({
          items: [
            {
              series: sampleSummary,
              watchlist_status: 'WATCHING',
              revision: 2,
            },
          ],
          next_cursor: null,
        });
      }
      return response({}, 404);
    }));

    render(
      <MemoryRouter initialEntries={['/series/101']}>
        <WatchlistControl seriesId={101} />
      </MemoryRouter>
    );

    expect(await screen.findByRole('heading', { name: 'Your watchlist' })).toBeInTheDocument();
    expect(screen.getByText('watching')).toBeInTheDocument();
    const select = screen.getByLabelText(/Watchlist status/i);
    expect(select).toHaveValue('WATCHING');

    const notifyCheck = screen.getByLabelText(/Notify me when new streaming releases or episodes arrive/i);
    expect(notifyCheck).not.toBeChecked();

    fireEvent.click(notifyCheck);
    expect(notifyCheck).toBeChecked();
    expect(localStorage.getItem('tv_notify_101')).toBe('true');
  });

  it('renders watchlist page with human-readable language name and active OTT providers', async () => {
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      if (url.includes('/me/series/watchlist')) {
        return response({
          items: [
            {
              series: sampleSummary,
              watchlist_status: 'PLAN_TO_WATCH',
              revision: 1,
            },
          ],
          next_cursor: null,
        });
      }
      if (url.includes('/availability')) {
        return response({
          availability_status: 'available_now',
          state: 'PRESENT',
          offers: [
            {
              id: 501,
              availability_status: 'available_now',
              state: 'PRESENT',
              provider: { id: 1, name: 'Netflix', slug: 'netflix' },
            },
          ],
        });
      }
      return response({}, 404);
    }));

    render(
      <MemoryRouter initialEntries={['/account/series']}>
        <WatchlistPage />
      </MemoryRouter>
    );

    expect(await screen.findByRole('heading', { level: 1, name: 'Series watchlist' })).toBeInTheDocument();
    expect(await screen.findByRole('link', { name: 'Sacred Games' })).toBeInTheDocument();

    // Human-readable language name formatted from 'hi' to 'Hindi'
    expect(screen.getByText('Hindi')).toBeInTheDocument();

    // Streaming badge
    expect(await screen.findByText('Netflix')).toBeInTheDocument();

    // Status pill
    expect(screen.getByText('plan to watch')).toBeInTheDocument();

    // Quick remove button
    expect(screen.getByRole('button', { name: 'Remove Sacred Games from watchlist' })).toBeInTheDocument();
  });

  it('renders episode viewing progress with percentage and toggle button', async () => {
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      if (url.includes('/me/series/101/progress')) {
        return response({
          items: [
            { episode_id: 1, watched: true, completed_at: '2026-11-01T00:00:00Z', revision: 1 },
            { episode_id: 2, watched: false, completed_at: null, revision: 0 },
          ],
          next_cursor: null,
        });
      }
      return response({}, 404);
    }));

    const episodes = [
      { id: 1, episode_number: 1, name: 'Ashwathama' },
      { id: 2, episode_number: 2, name: 'Hapi' },
    ];

    render(
      <MemoryRouter>
        <ProgressControls seriesId={101} episodes={episodes} />
      </MemoryRouter>
    );

    expect(await screen.findByRole('heading', { name: 'Your viewing progress' })).toBeInTheDocument();
    expect(screen.getByText(/1 of 2 loaded episodes marked watched \(50%\)/)).toBeInTheDocument();

    const unwatchedBtn = screen.getByRole('button', { name: 'Mark unwatched: Ashwathama' });
    expect(unwatchedBtn).toHaveAttribute('aria-pressed', 'true');

    const watchedBtn = screen.getByRole('button', { name: 'Mark watched: Hapi' });
    expect(watchedBtn).toHaveAttribute('aria-pressed', 'false');
  });
});
