export const ROOM_CODE = /^[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{6}$/;
export function roomJoinPath(code) {
  if (!ROOM_CODE.test(code)) throw new Error("Invalid room code");
  return `/games/join?code=${code}`;
}
export function roomJoinURL(code, origin=window.location.origin) {
  return new URL(roomJoinPath(code),origin).href;
}
