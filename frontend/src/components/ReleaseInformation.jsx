import React, { useId, useState } from "react";

const PREVIEW_LIMIT = 5;

export default function ReleaseInformation({ entries }) {
  const [expanded, setExpanded] = useState(false);
  const id = useId();
  const visible = expanded ? entries : entries.slice(0, PREVIEW_LIMIT);

  return (
    <section aria-labelledby={`${id}-heading`}>
      <h2 id={`${id}-heading`}>Release information</h2>
      <div id={`${id}-entries`}>
        {visible.map((item, index) => (
          <p key={index}>
            {item.country}: {item.date} · {item.type}
            {item.certification && ` · ${item.certification}`}
            {item.note && ` · ${item.note}`}
          </p>
        ))}
      </div>
      {entries.length > PREVIEW_LIMIT && (
        <div className="movie-collection-controls">
          <button
            type="button"
            aria-expanded={expanded}
            aria-controls={`${id}-entries`}
            onClick={() => setExpanded(value => !value)}
          >
            {expanded ? "Show Less" : "View More"}
          </button>
        </div>
      )}
    </section>
  );
}
