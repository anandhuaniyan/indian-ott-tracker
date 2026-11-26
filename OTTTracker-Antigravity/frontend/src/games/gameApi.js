import { get, userGet, userPost } from "../services/api";

export const gameApi = {
  catalogue: () => get("/api/v1/games", { maxAge: 0 }),
  leaderboard: (key) =>
    get(`/api/v1/games/${key}/leaderboard?limit=5`, { maxAge: 0 }),
  personalBest: (key) => userGet(`/api/v1/games/${key}/me`),
  session: (key) => userPost(`/api/v1/games/${key}/session`, {}),
  submit: (key, sessionToken, score) =>
    userPost(`/api/v1/games/${key}/score`, {
      session_token: sessionToken,
      score,
    }),
};
