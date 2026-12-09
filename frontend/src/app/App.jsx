import React, { lazy, Suspense, useEffect, useState } from "react";
import { Link, NavLink, Navigate, Route, Routes, useLocation, useParams } from "react-router-dom";
import { privacyCopy, cookieCopy } from '../services/privacyCopy';
import AmbientLight from "../components/AmbientLight";
import Seo from "../components/Seo";
import { tvEnabled } from "../features/tv/config";
import { ForgotPasswordPage, LoginPage, ResetPasswordPage, SignupPage, UserAuthControls, VerifyEmailPage } from "../pages/Auth";
import { isPrivateRoute } from "../services/privateRoutes";

const page = name => lazy(() => import("../pages/Public").then(module => ({ default: module[name] })));
const admin = name => lazy(() => import("../pages/Admin").then(module => ({ default: module[name] })));
const deep = name => lazy(() => import("../pages/DeepSearch").then(module => ({ default: module[name] })));
const Instagram = lazy(() => import("../pages/Instagram"));
const TvApp = lazy(() => import("../features/tv/TvApp"));
const SearchPage = lazy(() => import("../pages/Search"));
const AIActivity = lazy(() => import("../pages/AIActivity").then(module => ({ default: module.AIActivity })));
const AIActivityRun = lazy(() => import("../pages/AIActivity").then(module => ({ default: module.AIActivityRun })));
const AIActivityMovie = lazy(() => import("../pages/AIActivity").then(module => ({ default: module.AIActivityMovie })));
const DonatePage = lazy(() => import("../pages/Donate").then(module => ({ default: module.DonatePage })));
const AdminDonationsPage = lazy(() => import("../pages/Donate").then(module => ({ default: module.AdminDonationsPage })));
const SupportPage = lazy(() => import("../pages/Support").then(module => ({ default: module.SupportPage })));
const AdminSupportPage = lazy(() => import("../pages/Support").then(module => ({ default: module.AdminSupportPage })));
const Games = lazy(() => import("../pages/Games"));
const RoomJoin = lazy(() => import("../games/RoomJoin"));
const Chess = lazy(() => import("../games/Chess"));
const SequenceFinder = lazy(() => import("../games/SequenceFinder"));
const ReaderLibrary = lazy(() => import("../pages/ReadersCorner").then(module => ({ default: module.ReaderLibrary })));
const ReaderNovelPage = lazy(() => import("../pages/ReadersCorner").then(module => ({ default: module.ReaderNovelPage })));
const ReaderChapterPage = lazy(() => import("../pages/ReadersCorner").then(module => ({ default: module.ReaderChapterPage })));
const ReaderAdmin = lazy(() => import("../pages/ReaderAdmin"));
const DreamCastAdmin = lazy(() => import("../pages/DreamCastAdmin"));
const FarmBuild = lazy(() => import("../games/FarmBuild"));
const BubbleShooter = lazy(() => import("../games/BubbleShooter"));
const FruitMerge = lazy(() => import("../games/FruitMerge"));
const ColorSort = lazy(() => import("../games/ColorSort"));
const PixelArt = lazy(() => import("../games/PixelArt"));
const BlockKey = lazy(() => import("../games/BlockKey"));
const Snake = lazy(() => import("../games/Snake"));
const CineGuess = lazy(() => import("../games/CineGuess"));
const ArcadeGame = lazy(() => import("../games/ArcadeGame"));
const PropertyEmpire = lazy(() => import("../games/PropertyEmpire"));
const FiveLines = lazy(() => import("../games/FiveLines"));
const ColorClash = lazy(() => import("../games/ColorClash"));
const ReverseChaos = lazy(() => import("../games/ReverseChaos"));
const Home = page("Home"), Discover = page("Discover"), Browse = page("Browse"), Ott = page("Ott"), OttPlatform = page("OttPlatform"), Movie = page("Movie"), Person = page("Person"), Calendar = page("Calendar"), Request = page("Request"), Legal = page("Legal"), ContactPage = page("ContactPage"), TrustPage = page("TrustPage"), Updates = page("Updates"), UpdateArticle = page("UpdateArticle");
const AdminLogin = admin("Login"), Dashboard = admin("Dashboard"), Requests = admin("Requests"), RequestDetail = admin("RequestDetail"), ContactRequests = admin("ContactRequests"), Maintenance = admin("Maintenance"), Movies = admin("Movies"), Discovery = admin("Discovery"), ResearchHistory = admin("ResearchHistory"), ResearchRunDetail = admin("ResearchRunDetail"), Comments = admin("Comments"), ContentSafety = admin("ContentSafety"), DataHealth = admin("DataHealth"), Images = admin("Images"), OttResearch = admin("OttResearch"), OttGoldSet = admin("OttGoldSet"), Jobs = admin("Jobs"), Notifications = admin("Notifications"), Sources = admin("Sources"), SystemHealth = admin("SystemHealth"), Pinterest = admin("Pinterest"), GamesScores = admin("GamesScores"), SeriesAdmin = admin("SeriesAdmin");
const DeepMovie = deep("DeepMovie"), DeepPerson = deep("DeepPerson");
const HubPage = lazy(() => import("../pages/HubPage"));
export const SHOW_READERS_CORNER = false;
export const ottUpdatesEnabled = () => import.meta.env.VITE_ENABLE_OTT_UPDATES === "true";

const MovieRouteSwitch = () => {
  const { id } = useParams();
  if (id && id.includes("-on-")) {
    return <HubPage mediaType="movies" />;
  }
  return <Movie />;
};

const Missing = () => <main className="loading"><Seo title="Page not found" description="The requested OTT Tracker page could not be found." noindex /><h1>Page not found</h1><Link to="/">Return home</Link></main>;
const PrivateRouteSeo = () => {
  const location = useLocation();
  return isPrivateRoute(location.pathname)
    ? <Seo title="Private page" description="This page is not included in public search results." noindex />
    : null;
};
export const isSeriesRoute = (pathname, search = "") => (
  pathname.startsWith("/series") ||
  pathname.startsWith("/anime") ||
  pathname.startsWith("/account/series") ||
  pathname === "/request-series" ||
  (pathname === "/request" && new URLSearchParams(search).get("tab") === "series")
);

export const isMovieRoute = (pathname, search = "") => (
  pathname === "/" ||
  pathname === "/discover" ||
  pathname === "/search" ||
  pathname === "/ott" ||
  pathname.startsWith("/ott/") ||
  pathname.startsWith("/calendar") ||
  pathname.startsWith("/movies") ||
  pathname.startsWith("/people") ||
  pathname.startsWith("/genres") ||
  pathname.startsWith("/languages") ||
  pathname === "/request-movie" ||
  (pathname === "/request" && new URLSearchParams(search).get("tab") !== "series") ||
  pathname.startsWith("/updates") ||
  pathname.startsWith("/deep-search")
);

export const getInitialMediaMode = (pathname, search = "") => {
  if (!tvEnabled()) return "movies";
  if (isSeriesRoute(pathname, search)) return "series";
  if (isMovieRoute(pathname, search)) return "movies";
  try {
    const stored = sessionStorage.getItem("otttracker_media_mode");
    if (stored === "series" || stored === "movies") return stored;
  } catch { }
  return "movies";
};

export const Shell = ({ children }) => {
  const [identity, setIdentity] = useState(undefined);
  const updates = ottUpdatesEnabled();
  const location = useLocation();
  const [mediaMode, setMediaMode] = useState(() => getInitialMediaMode(location.pathname, location.search));

  useEffect(() => {
    if (!tvEnabled()) {
      setMediaMode("movies");
      return;
    }
    if (isSeriesRoute(location.pathname, location.search)) {
      setMediaMode("series");
      try { sessionStorage.setItem("otttracker_media_mode", "series"); } catch { }
    } else if (isMovieRoute(location.pathname, location.search)) {
      setMediaMode("movies");
      try { sessionStorage.setItem("otttracker_media_mode", "movies"); } catch { }
    }
  }, [location.pathname, location.search]);

  const effectiveMode = !tvEnabled()
    ? "movies"
    : isSeriesRoute(location.pathname, location.search)
      ? "series"
      : isMovieRoute(location.pathname, location.search)
        ? "movies"
        : mediaMode;
  const isSeries = effectiveMode === "series";
  const isMovie = !isSeries;

  const selectMode = (mode) => {
    setMediaMode(mode);
    try { sessionStorage.setItem("otttracker_media_mode", mode); } catch { }
  };
  return <><AmbientLight /><header><div className="site-bar"><Link className="brand" to="/" aria-label="OTT Tracker home" onClick={() => selectMode("movies")}><img src="/branding/ott-tracker-icon.svg?v=1" width="34" height="34" alt="" aria-hidden="true" /><span>OTT <span className="brand-accent">Tracker</span></span></Link>{tvEnabled() && <div className="media-switcher" role="tablist" aria-label="Media types"><Link to="/" className={`media-tab ${isMovie ? "active" : ""}`} role="tab" aria-selected={isMovie} aria-label="Movies" onClick={() => selectMode("movies")}>Movies</Link><Link to="/series" className={`media-tab ${isSeries ? "active" : ""}`} role="tab" aria-selected={isSeries} aria-label="Series" onClick={() => selectMode("series")}>Series</Link></div>}<nav aria-label="Primary navigation">{isMovie ? (<><NavLink to="/discover">Discover</NavLink><NavLink to="/search">Search</NavLink><NavLink to="/calendar/this-week">OTT Calendar</NavLink><NavLink to="/request-movie" onClick={() => selectMode("movies")}>Request a movie</NavLink>{identity?.role === "ADMIN" && <NavLink to="/admin">Admin</NavLink>}{SHOW_READERS_CORNER && <NavLink to="/readers-corner">Reader's Corner</NavLink>}{identity?.support_eligible && <NavLink to="/support">Support</NavLink>}{updates && <NavLink to="/updates">OTT Updates</NavLink>}<NavLink to="/ott">OTT</NavLink><NavLink to="/games">Games</NavLink><NavLink to="/donate">Donate</NavLink></>) : (<><NavLink to="/series" end>All Series</NavLink><NavLink to="/series/discover">Discover</NavLink><NavLink to="/series/calendar">OTT Calendar</NavLink><NavLink to="/anime">Anime</NavLink><NavLink to="/request-series" onClick={() => selectMode("series")}>Request a series</NavLink>{identity?.role === "ADMIN" && <NavLink to="/admin">Admin</NavLink>}{SHOW_READERS_CORNER && <NavLink to="/readers-corner">Reader's Corner</NavLink>}{identity?.support_eligible && <NavLink to="/support">Support</NavLink>}<NavLink to="/series/ott">OTT</NavLink><NavLink to="/games">Games</NavLink><NavLink to="/donate">Donate</NavLink></>)}</nav><UserAuthControls onIdentityChange={setIdentity} /></div></header>{children}<footer><div className="site-bar footer-grid"><nav aria-label="About and editorial"><Link to="/about">About</Link><Link to="/methodology">Methodology</Link><Link to="/editorial-policy">Editorial Policy</Link><Link to="/sources">Sources</Link><Link to="/corrections">Corrections</Link>{updates && <Link to="/updates">OTT Updates</Link>}<Link to="/request-movie" onClick={() => selectMode("movies")}>Request a movie</Link>{tvEnabled() && <Link to="/request-series" onClick={() => selectMode("series")}>Request a series</Link>}</nav><nav aria-label="Legal and contact"><Link to="/contact">Contact</Link><Link to="/privacy">Privacy</Link><Link to="/terms">Terms</Link><Link to="/cookies">Cookies</Link><button className="link-button" onClick={() => window.dispatchEvent(new Event("open-cookie-preferences"))}>Cookie preferences</button></nav></div></footer></>;
};

export default function App() {
  return <Shell><PrivateRouteSeo /><Suspense fallback={<main className="loading">Loading…</main>}><Routes>
    {tvEnabled() && <><Route path="/series/*" element={<TvApp />} /><Route path="/anime" element={<TvApp mode="anime" />} /><Route path="/account/series" element={<TvApp mode="account" />} /><Route path="/request-series" element={<Request key="request-series" defaultTab="series" />} /></>}
    <Route path="/admin/dream-cast" element={<DreamCastAdmin />} />
    <Route path="/" element={<Home />} /><Route path="/discover" element={<Discover />} /><Route path="/search" element={<SearchPage />} />
    <Route path="/readers-corner" element={<ReaderLibrary />} /><Route path="/readers-corner/:slug" element={<ReaderNovelPage />} /><Route path="/readers-corner/:slug/read/:chapterId" element={<ReaderChapterPage />} /><Route path="/admin/readers-corner" element={<ReaderAdmin />} />
    <Route path="/games" element={<Games />} /><Route path="/games/farm-build" element={<FarmBuild />} /><Route path="/games/bubble-shooter" element={<BubbleShooter />} /><Route path="/games/fruit-merge" element={<FruitMerge />} /><Route path="/games/color-sort" element={<ColorSort />} /><Route path="/games/pixel-art" element={<PixelArt />} /><Route path="/games/block-key" element={<BlockKey />} /><Route path="/games/snake" element={<Snake />} /><Route path="/games/cine-guess" element={<CineGuess />} />
    <Route path="/games/property-empire" element={<PropertyEmpire />} /><Route path="/games/five-lines" element={<FiveLines />} /><Route path="/games/color-clash" element={<ColorClash />} /><Route path="/games/reverse-chaos" element={<ReverseChaos />} />
    {['neon-lane', 'tower-drop', 'orbit-escape', 'color-rush', 'meteor-defender', 'bridge-runner', 'memory-blitz', 'gravity-flip', 'number-merge-rush', 'laser-maze', 'movie-rush'].map(key => <Route key={key} path={`/games/${key}`} element={<ArcadeGame key={key} gameKey={key} />} />)}
    <Route path="/genres/:slug" element={<Browse />} /><Route path="/languages/:code" element={<Browse />} />
    <Route path="/ott" element={<Ott />} /><Route path="/ott/:platform" element={<OttPlatform />} />
    <Route path="/games/join" element={<RoomJoin />} />
    <Route path="/games/chess" element={<Chess />} />
    <Route path="/games/sequence-finder" element={<SequenceFinder />} />
    <Route path="/login" element={<LoginPage />} /><Route path="/signup" element={<SignupPage />} /><Route path="/verify-email" element={<VerifyEmailPage />} /><Route path="/forgot-password" element={<ForgotPasswordPage />} /><Route path="/reset-password" element={<ResetPasswordPage />} />
    <Route path="/movies/:id" element={<MovieRouteSwitch />} /><Route path="/people/:id" element={<Person />} /><Route path="/calendar/:period" element={<Calendar />} />    <Route path="/request" element={<Request key="request-default" />} /><Route path="/request-movie" element={<Request key="request-movie" />} /><Route path="/support" element={<SupportPage />} /><Route path="/donate" element={<DonatePage />} />
    <Route path="/updates" element={ottUpdatesEnabled() ? <Updates /> : <Navigate to="/" replace />} /><Route path="/updates/:slug" element={ottUpdatesEnabled() ? <UpdateArticle /> : <Navigate to="/" replace />} />
    <Route path="/methodology" element={<TrustPage kind="methodology" />} /><Route path="/editorial-policy" element={<TrustPage kind="editorial-policy" />} /><Route path="/corrections" element={<TrustPage kind="corrections" />} /><Route path="/sources" element={<TrustPage kind="sources" />} />
    <Route path="/deep-search" element={<Navigate to="/search?mode=deep" replace />} /><Route path="/deep-search/movie/:tmdbId" element={<DeepMovie />} /><Route path="/deep-search/person/:tmdbPersonId" element={<DeepPerson />} />
    <Route path="/admin/instagram" element={<Instagram />} /><Route path="/admin/login" element={<AdminLogin />} /><Route path="/admin" element={<Dashboard />} /><Route path="/admin/support" element={<AdminSupportPage />} /><Route path="/admin/donations" element={<AdminDonationsPage />} /><Route path="/admin/games" element={<GamesScores />} /><Route path="/admin/ai-activity" element={<AIActivity />} /><Route path="/admin/ai-activity/runs/:runId" element={<AIActivityRun />} /><Route path="/admin/ai-activity/movies/:activityId" element={<AIActivityMovie />} /><Route path="/admin/requests" element={<Requests />} /><Route path="/admin/requests/:requestId" element={<RequestDetail />} /><Route path="/admin/contact-requests" element={<ContactRequests />} /><Route path="/admin/contact-requests/:requestId" element={<ContactRequests />} /><Route path="/admin/maintenance" element={<Maintenance />} /><Route path="/admin/movies" element={<Movies />} /><Route path="/admin/series" element={<SeriesAdmin />} /><Route path="/admin/discovery" element={<Discovery />} /><Route path="/admin/research-history" element={<ResearchHistory />} /><Route path="/admin/research-history/:runId" element={<ResearchRunDetail />} /><Route path="/admin/comments" element={<Comments />} /><Route path="/admin/content-safety" element={<ContentSafety />} /><Route path="/admin/data-health" element={<DataHealth />} /><Route path="/admin/images" element={<Images />} /><Route path="/admin/ott-research" element={<OttResearch />} /><Route path="/admin/ott-gold-set" element={<OttGoldSet />} /><Route path="/admin/jobs" element={<Jobs />} /><Route path="/admin/notifications" element={<Notifications />} /><Route path="/admin/sources" element={<Sources />} /><Route path="/admin/system-health" element={<SystemHealth />} /><Route path="/admin/pinterest" element={<Pinterest />} />
    <Route path="/about" element={<Legal title="About OTTTracker" description="Learn what OTTTracker tracks, how it verifies movie and streaming information, and the limits of its coverage."><h2>Movie releases and streaming availability, made clearer</h2><p>OTTTracker is an independent movie discovery and release-tracking service. It brings together theatrical dates, streaming platforms, OTT release dates, trailers, ratings, cast and crew so viewers can understand when a movie arrives and where it may be watched legally.</p><p>Coverage is strongest across Malayalam, Tamil, Telugu, Hindi, Kannada and English cinema, with a growing international catalogue including Korean and Japanese movies. Coverage depth varies by title and region.</p><h2>Verification before certainty</h2><p>Third-party metadata is a starting point, not automatic confirmation. OTTTracker distinguishes a known platform from a confirmed date, records when information was checked, and avoids presenting unsupported rumours as facts. Read the <Link to="/methodology">methodology</Link> and <Link to="/sources">source policy</Link>.</p><h2>What OTTTracker does not do</h2><p>OTTTracker does not host, upload or distribute movies and does not provide piracy links. Streaming availability and dates can change; always confirm the current offer on the linked platform.</p><h2>Accountability</h2><p>We explain how updates are reviewed in the <Link to="/editorial-policy">editorial policy</Link>. If something is wrong, use the <Link to="/corrections">corrections process</Link> or <Link to="/contact">contact page</Link>.</p></Legal>} />
    <Route path="/contact" element={<ContactPage />} />
    <Route path="/privacy" element={<Legal title="Privacy Policy">{privacyCopy.map(copy => <p key={copy}>{copy}</p>)}</Legal>} />
    <Route path="/terms" element={<Legal title="Terms of Service"><p>The service is provided for movie discovery and informational use. Movie metadata, dates, ratings and streaming availability may be delayed, incomplete or changed by their source providers.</p><p>Verify availability and pricing on the linked provider before subscribing, renting or purchasing. Do not misuse the request form, attempt unauthorized administrative access, or interfere with the service.</p><p>Third-party names, artwork and trademarks belong to their respective owners. Links do not imply endorsement.</p></Legal>} />
    <Route path="/cookies" element={<Legal title="Cookie Policy">{cookieCopy.map(copy => <p key={copy}>{copy}</p>)}</Legal>} />
    <Route path="*" element={<Missing />} />
  </Routes></Suspense></Shell>;
}
