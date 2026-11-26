/** @typedef {{items: Array, next_cursor: string|null}} CursorPage */
/** @typedef {{id:number, kind:'series', name:string, original_name:string|null,
 * canonical_path:string, original_language:string|null, status:string|null,
 * poster_path:string|null, backdrop_path:string|null,
 * air_date:{value:string|null,precision:'DAY'|'UNKNOWN'},
 * classification:{anime:string,distribution:string[]}}} SeriesSummary */
/** @typedef {{episode_id:number,watched:boolean,completed_at:string|null,revision:number}} EpisodeProgress */
/** @typedef {{series:SeriesSummary,watchlist_status:string,revision:number}} WatchlistEntry */
// Documentation types follow app/schemas/series.py. No alternate API contract.
export {};
