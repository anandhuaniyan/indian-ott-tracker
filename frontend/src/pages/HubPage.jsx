import React, { useEffect, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import Seo, { breadcrumbJsonLd } from "../components/Seo";
import { Card } from "../components/ui";
import { SeriesGrid } from "../features/tv/components";
import { get } from "../services/api";

export default function HubPage({ mediaType = "movies" }) {
  const params = useParams();
  const hubSlug = params.hubSlug || params.id;
  const [searchParams, setSearchParams] = useSearchParams();
  const sort = searchParams.get("sort") || "popularity";
  const page = parseInt(searchParams.get("page") || "1", 10);

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeHubs, setActiveHubs] = useState(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);

    get(`/api/v1/hubs/${mediaType}/${hubSlug}?sort=${sort}&page=${page}`)
      .then((res) => {
        if (!active) return;
        setData(res);
        setLoading(false);
      })
      .catch((err) => {
        if (!active) return;
        setError(err);
        setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [mediaType, hubSlug, sort, page]);

  useEffect(() => {
    get("/api/v1/hubs/active")
      .then((res) => setActiveHubs(res))
      .catch(() => {});
  }, []);

  if (loading) {
    return <main className="loading" aria-live="polite">Loading verified titles…</main>;
  }

  if (error || !data) {
    return (
      <main className="loading">
        <Seo title="Hub not found" description="This OTT Tracker landing page could not be found." noindex />
        <h1>Page not found</h1>
        <p>No titles were found for this language and platform combination.</p>
        <Link to={mediaType === "series" ? "/series" : "/discover"}>
          Return to {mediaType === "series" ? "Series Catalogue" : "Movies Discover"}
        </Link>
      </main>
    );
  }

  const { language, platform, total_count, items, total_pages, seo, faq } = data;
  const isSeries = mediaType === "series";

  // Build JSON-LD
  const itemListLd = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: seo.title,
    description: seo.description,
    numberOfItems: total_count,
    itemListElement: items.map((item, idx) => ({
      "@type": "ListItem",
      position: idx + 1,
      name: item.title || item.name,
      url: `https://otttracker.in/${mediaType}/${item.id}`,
    })),
  };

  const faqLd = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: (faq || []).map((f) => ({
      "@type": "Question",
      name: f.question,
      acceptedAnswer: {
        "@type": "Answer",
        text: f.answer,
      },
    })),
  };

  const breadcrumbLd = breadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: isSeries ? "Series" : "Movies", path: isSeries ? "/series" : "/discover" },
    { name: platform.name, path: isSeries ? "/series/ott" : `/ott/${platform.slug}` },
    { name: `${language.name} on ${platform.name}`, path: seo.canonical_path },
  ]);

  const allMediaHubs = activeHubs ? activeHubs[mediaType] || [] : [];
  const relatedPlatforms = allMediaHubs.filter(
    (h) => h.language_code === language.code && h.platform_slug !== platform.slug
  );
  const relatedLanguages = allMediaHubs.filter(
    (h) => h.platform_slug === platform.slug && h.language_code !== language.code
  );

  return (
    <main className="hub-page site-bar">
      <Seo
        title={seo.title}
        description={seo.description}
        canonicalPath={seo.canonical_path}
        jsonLd={[itemListLd, faqLd, breadcrumbLd]}
      />

      {/* Header bar */}
      <section className="hub-header" aria-labelledby="hub-heading">
        <nav className="hub-breadcrumbs" aria-label="Breadcrumb">
          <Link to="/">Home</Link>
          <span aria-hidden="true"> / </span>
          <Link to={isSeries ? "/series" : "/discover"}>{isSeries ? "Series" : "Movies"}</Link>
          <span aria-hidden="true"> / </span>
          <Link to={isSeries ? "/series/ott" : `/ott/${platform.slug}`}>{platform.name}</Link>
          <span aria-hidden="true"> / </span>
          <span aria-current="page">{language.name} on {platform.name}</span>
        </nav>

        <div className="hub-title-row">
          <h1 id="hub-heading">{language.name} {isSeries ? "TV Series" : "Movies"} on {platform.name}</h1>
          <span className="hub-count-badge" aria-label={`${total_count} verified titles`}>
            {total_count} Verified Titles
          </span>
        </div>
        <p className="hub-subtitle">
          Streaming in India on {platform.name} · Verified legal OTT availability with ratings & release dates
        </p>

        {/* Toolbar / Sort controls */}
        <div className="toolbar hub-toolbar">
          <label htmlFor="hub-sort">Sort by</label>
          <select
            id="hub-sort"
            value={sort}
            onChange={(e) => {
              setSearchParams({ sort: e.target.value, page: "1" });
            }}
          >
            <option value="popularity">Most Popular</option>
            <option value="highest-rated">Highest IMDb Rating</option>
            <option value="latest">Latest Release</option>
            <option value="name">Alphabetical (A–Z)</option>
          </select>
        </div>
      </section>

      {/* Grid of titles */}
      <section className="hub-content" aria-label="Titles listing">
        {isSeries ? (
          <SeriesGrid items={items} />
        ) : (
          <div className="grid">
            {items.map((movie) => (
              <Card key={movie.id} movie={movie} />
            ))}
          </div>
        )}

        {/* Pagination */}
        {total_pages > 1 && (
          <nav className="toolbar hub-pagination" aria-label="Hub pagination">
            <button
              disabled={page <= 1}
              onClick={() => setSearchParams({ sort, page: String(page - 1) })}
            >
              Previous
            </button>
            <span>
              Page {page} of {total_pages}
            </span>
            <button
              disabled={page >= total_pages}
              onClick={() => setSearchParams({ sort, page: String(page + 1) })}
            >
              Next
            </button>
          </nav>
        )}
      </section>

      {/* Data-Driven FAQs */}
      {faq && faq.length > 0 && (
        <section className="hub-faq-section" aria-labelledby="hub-faq-heading">
          <h2 id="hub-faq-heading">Frequently Asked Questions</h2>
          <div className="hub-faq-list">
            {faq.map((item, idx) => (
              <details key={idx} className="hub-faq-item" open={idx === 0}>
                <summary className="hub-faq-question">{item.question}</summary>
                <p className="hub-faq-answer">{item.answer}</p>
              </details>
            ))}
          </div>
        </section>
      )}

      {/* Internal Cross-Linking Section */}
      <section className="hub-links-section" aria-labelledby="hub-links-heading">
        <h2 id="hub-links-heading">Explore Related OTT Streaming Hubs</h2>
        <div className="hub-links-columns">
          {relatedPlatforms.length > 0 && (
            <div className="hub-links-group">
              <h3>More Platforms for {language.name} {isSeries ? "Series" : "Movies"}</h3>
              <div className="hub-links-pills">
                {relatedPlatforms.map((h) => (
                  <Link key={h.hub_slug} to={h.path} className="hub-pill">
                    {language.name} on {h.platform_name} ({h.count})
                  </Link>
                ))}
              </div>
            </div>
          )}
          {relatedLanguages.length > 0 && (
            <div className="hub-links-group">
              <h3>More Indian Languages on {platform.name}</h3>
              <div className="hub-links-pills">
                {relatedLanguages.map((h) => (
                  <Link key={h.hub_slug} to={h.path} className="hub-pill">
                    {h.language_name} on {platform.name} ({h.count})
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      </section>
    </main>
  );
}
