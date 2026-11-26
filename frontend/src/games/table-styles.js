// Table presentation is critical, not an optional lazy-route dependency.
// Loading this from the entry point makes Vite emit a render-blocking stylesheet.
// Its lazy preloader otherwise marks shared CSS as seen before it has loaded:
// a concurrent/subsequent route import can render a table without its styles.
import "./games.css";
import "./mobile-games.css";
import "./control-layout.css";
import "./room-controls.css";
import "./multiplayer.css";
import "./multiplayer-premium.css";
import "./table-polish.css";
import "./table-motion.css";
import "./game-stage.css";
import "./kinetic-table.css";
import "./classic-table.css";
import "./chess.css";
