// Separate deterministic QA; preserves the earlier disposable rooms.
import base from "./vite.multiplayer-local.config.js";
export default {...base,server:{...base.server,port:5191,proxy:{
  "/api":{target:"http://127.0.0.1:8020",ws:true},
  "/__games_test__":"http://127.0.0.1:8020",
}}};
