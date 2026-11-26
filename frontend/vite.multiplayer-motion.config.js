// Separate deterministic QA; preserves the earlier disposable rooms.
import base from "./vite.multiplayer-local.config.js";
// High-volume browser QA needs game sockets, not an extra HMR socket per reload.
// Only this disposable preview disables hot reload; normal dev/build configs stay intact.
export default {...base,server:{...base.server,port:5191,hmr:false,proxy:{
  "/api":{target:"http://127.0.0.1:8020",ws:true},
  "/__games_test__":"http://127.0.0.1:8020",
}}};
