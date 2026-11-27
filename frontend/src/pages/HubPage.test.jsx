import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import HubPage from './HubPage';

// Mock fetch
const mockHubData = {
  hub_slug: 'malayalam-on-prime-video',
  media_type: 'movies',
  language_code: 'ml',
  language_name: 'Malayalam',
  language_slug: 'malayalam',
  platform_slug: 'prime-video',
  platform_name: 'Prime Video',
  page: 1,
  limit: 24,
  total: 5,
  items: [
    { id: 1, title: 'Malayalam Movie 1', release_date: '2023-01-01', poster_url: '/p1.jpg', slug: 'movie-1' },
    { id: 2, title: 'Malayalam Movie 2', release_date: '2023-02-01', poster_url: '/p2.jpg', slug: 'movie-2' },
    { id: 3, title: 'Malayalam Movie 3', release_date: '2023-03-01', poster_url: '/p3.jpg', slug: 'movie-3' },
  ],
  related_hubs: [
    { slug: 'tamil-on-prime-video', label: 'Tamil Movies on Prime Video', count: 12 },
    { slug: 'malayalam-on-netflix', label: 'Malayalam Movies on Netflix', count: 8 },
  ],
  seo: {
    title: 'Malayalam Movies on Prime Video - Stream Online | OTT Tracker',
    description: 'Explore 5 Malayalam movies streaming on Prime Video.',
    canonical_url: 'https://otttracker.in/movies/malayalam-on-prime-video',
    faq: [
      {
        question: 'Which Malayalam movies are streaming on Prime Video?',
        answer: 'Currently, there are 5 Malayalam movies streaming on Prime Video, including Malayalam Movie 1 and Malayalam Movie 2.'
      },
      {
        question: 'Does Prime Video have Malayalam movies?',
        answer: 'Yes, Prime Video features a dedicated library of Malayalam cinema with official Indian streaming rights.'
      }
    ]
  }
};

describe('HubPage Component', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('renders loading state initially and then shows hub title and content', async () => {
    vi.spyOn(global, 'fetch').mockResolvedValueOnce({
      ok: true,
      json: async () => mockHubData,
    });

    render(
      <BrowserRouter>
        <HubPage mediaType="movies" hubSlugOverride="malayalam-on-prime-video" />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/Malayalam Movies on Prime Video/i)).toBeInTheDocument();
    });

    expect(screen.getByText('5 Titles')).toBeInTheDocument();
    expect(screen.getByText('Malayalam Movie 1')).toBeInTheDocument();
    expect(screen.getByText('Malayalam Movie 2')).toBeInTheDocument();
    expect(screen.getByText('Frequently Asked Questions')).toBeInTheDocument();
    expect(screen.getByText('Which Malayalam movies are streaming on Prime Video?')).toBeInTheDocument();
  });

  it('renders 404 state when API returns not found', async () => {
    vi.spyOn(global, 'fetch').mockResolvedValueOnce({
      ok: false,
      status: 404,
    });

    render(
      <BrowserRouter>
        <HubPage mediaType="movies" hubSlugOverride="invalid-hub" />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText(/Hub Not Found/i)).toBeInTheDocument();
    });
  });
});
