import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { get } from "../services/api";

let cachedHubs = null;

export default function HubsBrowseSection({ mediaType = "movies" }) {
  const [hubs, setHubs] = useState(() => (cachedHubs ? cachedHubs[mediaType] || [] : []));

  useEffect(() => {
    if (cachedHubs) {
      setHubs(cachedHubs[mediaType] || []);
      return;
    }
    get("/api/v1/hubs/active")
      .then((data) => {
        cachedHubs = data;
        setHubs(data[mediaType] || []);
      })
      .catch(() => {});
  }, [mediaType]);

  if (!hubs || hubs.length === 0) return null;

  return (
    <section className="hubs-browse-section" aria-labelledby="hubs-browse-heading">
      <div className="hubs-browse-header">
        <h2 id="hubs-browse-heading">Browse by Language & Platform</h2>
        <p className="hubs-browse-subtitle">
          Explore verified {mediaType === "series" ? "TV series" : "movies"} streaming across legal Indian OTT providers.
        </p>
      </div>
      <div className="hubs-browse-grid">
        {hubs.map((hub) => (
          <Link key={hub.hub_slug} to={hub.path} className="hub-browse-card">
            <span className="hub-browse-title">
              {hub.language_name} on {hub.platform_name}
            </span>
            <span className="hub-browse-badge">
              {hub.count} {mediaType === "series" ? "Series" : "Movies"}
            </span>
          </Link>
        ))}
      </div>
    </section>
  );
}
