import React, { useEffect } from "react";
import { Link } from "react-router-dom";
import LanguageTabs from "./LanguageTabs";
import Seo from "./Seo";
import { imageUrl } from "../services/api";
import { languageName } from "../services/languages";

export const CALENDAR_PERIODS = [
  "previous-week",
  "this-week",
  "next-week",
  "this-month",
];

export const formatCalendarDate = (value) => {
  if (!value) return null;
  const parsed = new Date(String(value).includes("T") ? value : `${value}T00:00:00Z`);
  if (Number.isNaN(parsed.getTime())) return null;
  return new Intl.DateTimeFormat(undefined, {
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  }).format(parsed);
};

export const calendarMonthValue = (value, offset) => {
  const current = new Date(`${value.slice(0, 7)}-01T00:00:00Z`);
  current.setUTCMonth(current.getUTCMonth() + offset);
  return current.toISOString().slice(0, 7);
};

export const calendarMonthLabel = (value) =>
  new Intl.DateTimeFormat(undefined, {
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  }).format(new Date(`${value.slice(0, 7)}-01T00:00:00Z`));

export const CalendarLoading = ({ label = "Loading release calendar…" } = {}) => (
  <main className="calendar-page" aria-busy="true" aria-live="polite">
    <div className="calendar-heading-skeleton skeleton" />
    <div className="calendar-controls-skeleton skeleton" />
    <span className="sr-only">{label}</span>
    <section className="calendar-date-group calendar-skeleton-group">
      <div className="calendar-date-skeleton skeleton" />
      <div className="calendar-grid">
        {Array.from({ length: 6 }, (_, index) => (
          <div className="calendar-card-skeleton" key={index}>
            <div className="calendar-poster-skeleton skeleton" />
            <div className="calendar-line-skeleton skeleton" />
            <div className="calendar-line-skeleton short skeleton" />
          </div>
        ))}
      </div>
    </section>
  </main>
);

const itemReleaseDate = (item, type) =>
  type === "ott"
    ? item.ott_release_date || item.release_date
    : item.theatrical_release_date || item.release_date;

export const CalendarReleaseCard = ({ item, type, mediaType = "movies" }) => {
  const releaseDate = itemReleaseDate(item, type);
  const language = item.language_name || languageName(item.language || item.original_language);
  const isOtt = type === "ott";
  const isSeries = mediaType === "series";
  const href = item.url || (isSeries ? `/series/${item.id}` : `/movies/${item.id}`);
  const title = item.title || item.name;
  const kindLabel = isOtt
    ? "OTT"
    : isSeries
      ? item.event_kind === "SERIES_PREMIERE"
        ? "Series Premiere"
        : item.event_kind === "SEASON_PREMIERE"
          ? "Season Premiere"
          : "Episode"
      : "Theatrical";
  const releaseAriaLabel = isSeries
    ? `${title}${item.season_label ? `, ${item.season_label}` : ""}, ${isOtt ? "OTT" : kindLabel.toLowerCase()} release ${formatCalendarDate(releaseDate)}`
    : `${title}, ${isOtt ? "OTT" : "theatrical"} release ${formatCalendarDate(releaseDate)}`;

  return (
    <article className="calendar-movie">
      <Link className="calendar-movie-link" to={href} aria-label={releaseAriaLabel}>
        <span className="calendar-poster">
          <img
            loading="lazy"
            decoding="async"
            src={item.poster_path ? imageUrl(item.poster_path, "w342") : item.poster_url || "/placeholder.svg"}
            srcSet={
              item.poster_path
                ? `${imageUrl(item.poster_path, "w185")} 185w, ${imageUrl(item.poster_path, "w342")} 342w, ${imageUrl(item.poster_path, "w500")} 500w`
                : undefined
            }
            sizes="(max-width: 600px) 46vw, (max-width: 1024px) 30vw, 210px"
            alt={`${title} poster`}
            onError={(event) => {
              event.currentTarget.onerror = null;
              event.currentTarget.src = "/placeholder.svg";
              event.currentTarget.removeAttribute("srcset");
            }}
          />
        </span>
        <span className="calendar-movie-info">
          <strong className="calendar-movie-title" title={title}>
            {title}
          </strong>
          {isSeries && (item.season_label || item.episode_count || item.is_anime) && (
            <span className="calendar-series-badges">
              {item.season_label && <span className="calendar-meta-pill">{item.season_label}</span>}
              {item.episode_count != null && (
                <span className="calendar-meta-pill">{item.episode_count} eps</span>
              )}
              {item.is_anime && <span className="calendar-meta-pill anime">Anime</span>}
            </span>
          )}
          <time dateTime={releaseDate}>{formatCalendarDate(releaseDate)}</time>
          <span>{language || "Language unavailable"}</span>
          <span className={`release-kind ${isOtt ? "ott" : "theatrical"}`}>
            {kindLabel}
          </span>
          {isOtt && item.ott_platform && (
            <span className="calendar-platform">
              {item.ott_releases?.length
                ? item.ott_releases
                    .map((release) => `${release.platform} (${formatCalendarDate(release.release_date)})`)
                    .join(" · ")
                : item.ott_platform}
            </span>
          )}
          {item.rating != null && (
            <span className="calendar-rating">
              {isSeries ? `★ ${Number(item.rating).toFixed(1)}` : `IMDb ★ ${Number(item.rating).toFixed(1)}`}
            </span>
          )}
        </span>
      </Link>
    </article>
  );
};

export default function ReleaseCalendarView({
  data,
  error,
  retry,
  period,
  periods = CALENDAR_PERIODS,
  requestedMonth = "",
  focusToday = false,
  todayRequest = 0,
  onTodayClick,
  tab,
  tabs,
  selectedLanguage = "all",
  onLanguageChange,
  languageFilterLabel,
  extraFilters = null,
  calendarHref,
  heroEyebrow = "Movie release calendar",
  heroDescription = "Browse movie releases by date, language, and release type.",
  seoTitle,
  seoDescription,
  canonicalPath,
  emptyHeading = "No releases found for this period",
  emptyDescription = "Try another month, release type, or language.",
  mediaType = "movies",
  loadingLabel = "Loading release calendar…",
}) {
  useEffect(() => {
    if (!data?.today || !focusToday) return;
    const section = document.getElementById(`release-date-${data.today}`);
    if (!section) return;
    const reducedMotion =
      typeof window.matchMedia === "function" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    section.scrollIntoView?.({
      behavior: reducedMotion ? "auto" : "smooth",
      block: "start",
    });
    section.focus?.({ preventScroll: true });
  }, [data, focusToday, selectedLanguage, tab, todayRequest]);

  if (error) {
    return (
      <main className="calendar-page">
        <Seo title={seoTitle || "Release calendar"} canonicalPath={canonicalPath} />
        <h1>Release calendar</h1>
        <div className="calendar-error" role="alert">
          <h2>Release information could not be loaded</h2>
          <p>Please try again.</p>
          <button type="button" onClick={retry}>Retry</button>
        </div>
      </main>
    );
  }
  if (!data) return <CalendarLoading label={loadingLabel} />;

  const periodLabel = requestedMonth
    ? calendarMonthLabel(data.start_date)
    : period.replaceAll("-", " ");
  const selected = data[tab] || { items: [], total: 0 };
  const items = selected.items || [];
  const groups = items.reduce((result, item) => {
    const value = itemReleaseDate(item, tab);
    if (!value) return result;
    if (!result.has(value)) result.set(value, []);
    result.get(value).push(item);
    return result;
  }, new Map());
  const todayIsInRange =
    data.today && data.start_date <= data.today && data.today <= data.end_date;
  if (todayIsInRange && !groups.has(data.today)) groups.set(data.today, []);
  const groupEntries = Array.from(groups.entries()).sort(([left], [right]) =>
    left.localeCompare(right),
  );
  const rangeMonth = data.start_date.slice(0, 7);
  const activeTabMeta = tabs.find((entry) => entry.id === tab);

  return (
    <main className="calendar-page">
      <Seo title={seoTitle} description={seoDescription} canonicalPath={canonicalPath} />
      <header className="calendar-hero">
        <p className="eyebrow">{heroEyebrow}</p>
        <h1 className="capitalize">{periodLabel} releases</h1>
        <p>{heroDescription}</p>
      </header>
      <nav className="calendar-month-nav" aria-label="Month navigation">
        <Link
          to={calendarHref("this-month", {
            month: calendarMonthValue(rangeMonth, -1),
            focus: null,
          })}
          aria-label={`Previous month, ${calendarMonthLabel(calendarMonthValue(rangeMonth, -1))}`}
        >
          <span aria-hidden="true">←</span> Previous month
        </Link>
        <strong>{calendarMonthLabel(rangeMonth)}</strong>
        <Link
          to={calendarHref("this-month", {
            month: calendarMonthValue(rangeMonth, 1),
            focus: null,
          })}
          aria-label={`Next month, ${calendarMonthLabel(calendarMonthValue(rangeMonth, 1))}`}
        >
          Next month <span aria-hidden="true">→</span>
        </Link>
        <Link
          className="calendar-today"
          to={calendarHref("this-month", {
            month: null,
            focus: "today",
            tab,
          })}
          aria-label={`Today, ${formatCalendarDate(data.today)}`}
          onClick={onTodayClick}
        >
          Today
        </Link>
      </nav>
      <nav className="chips period-nav" aria-label="Calendar period">
        {periods.map((item) => (
          <Link
            className={item === period ? "active" : ""}
            key={item}
            to={calendarHref(item, { month: null, focus: null })}
          >
            {item.replaceAll("-", " ")}
          </Link>
        ))}
      </nav>
      <div className="calendar-toolbar">
        <nav className="calendar-tabs" aria-label="Release type">
          {tabs.map((item) => (
            <Link
              key={item.id}
              className={tab === item.id ? "active" : ""}
              to={item.href}
            >
              {item.label}
            </Link>
          ))}
        </nav>
        {extraFilters}
      </div>
      <LanguageTabs
        value={selectedLanguage}
        languages={data.languages}
        onChange={onLanguageChange}
        label={languageFilterLabel}
        className="calendar-language-filter"
      />
      <section className="calendar-content" aria-live="polite">
        {groupEntries.length ? (
          groupEntries.map(([releaseDate, entries]) => {
            const dateId = `release-date-${releaseDate}`;
            const date = new Date(`${releaseDate}T00:00:00Z`);
            const weekday = new Intl.DateTimeFormat(undefined, {
              weekday: "long",
              timeZone: "UTC",
            }).format(date);
            const isToday = releaseDate === data.today;
            const timing = releaseDate > data.today
              ? "Upcoming"
              : isToday
                ? "Releasing today"
                : "Released";
            return (
              <section
                className={`calendar-date-group${isToday ? " today" : ""}`}
                aria-labelledby={`${dateId}-heading`}
                aria-label={isToday ? `Today, ${formatCalendarDate(releaseDate)}` : undefined}
                id={dateId}
                key={releaseDate}
                tabIndex={isToday ? -1 : undefined}
                ref={isToday && focusToday ? (node) => node?.focus({ preventScroll: true }) : undefined}
              >
                <header className="calendar-date-heading">
                  <div>
                    <span>{isToday ? "Today" : timing} · {weekday}</span>
                    <h2 id={`${dateId}-heading`}>
                      <time dateTime={releaseDate}>{formatCalendarDate(releaseDate)}</time>
                    </h2>
                  </div>
                  <small>{entries.length} {entries.length === 1 ? "release" : "releases"}</small>
                </header>
                {entries.length ? (
                  <div className="calendar-grid">
                    {entries.map((entry, index) => (
                      <CalendarReleaseCard
                        key={`${entry.id}-${entry.season_number ?? "s"}-${entry.ott_platform || tab}-${index}`}
                        item={entry}
                        type={tab}
                        mediaType={mediaType}
                      />
                    ))}
                  </div>
                ) : (
                  <div className="calendar-today-empty">
                    <strong>No releases today.</strong>
                    <span>
                      No {activeTabMeta?.emptyWord || (tab === "ott" ? "confirmed OTT" : "theatrical")} releases match the selected filters.
                    </span>
                  </div>
                )}
              </section>
            );
          })
        ) : (
          <div className="calendar-empty">
            <h2>{emptyHeading}</h2>
            <p>{emptyDescription}</p>
          </div>
        )}
      </section>
    </main>
  );
}
