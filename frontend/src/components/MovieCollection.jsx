import React, { useEffect, useId, useState } from "react";

const MOBILE_QUERY = "(max-width: 640px)";

export default function MovieCollection({ title, items, children }) {
  const [mobile, setMobile] = useState(() =>
    typeof window === "undefined" || !window.matchMedia ? true : window.matchMedia(MOBILE_QUERY).matches,
  );
  const [expanded, setExpanded] = useState(false);
  const id = useId();
  useEffect(() => {
    if (!window.matchMedia) return;
    const query = window.matchMedia(MOBILE_QUERY);
    const update = () => setMobile(query.matches);
    update();
    query.addEventListener("change", update);
    return () => query.removeEventListener("change", update);
  }, []);

  const limit = mobile ? 4 : 8;
  const visible = expanded ? items : items.slice(0, limit);
  if (!items.length) return null;
  return (
    <section className="movie-collection" aria-labelledby={`${id}-heading`}>
      <h2 id={`${id}-heading`}>{title}</h2>
      <div id={`${id}-items`}>{children(visible)}</div>
      {items.length > limit && (
        <div className="movie-collection-controls">
          <button
            type="button"
            aria-expanded={expanded}
            aria-controls={`${id}-items`}
            onClick={() => setExpanded(value => !value)}
          >
            {expanded ? "Show Less" : `View More ${title}`}
          </button>
        </div>
      )}
    </section>
  );
}
