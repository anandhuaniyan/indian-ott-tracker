import { useEffect, useRef, useState } from 'react';
import { pageData, tvRequest } from './api';

// Abort and clear stale data synchronously on URL changes, including country/scope.
export function useTvResource(path, { page = false, privateRequest = false } = {}) {
  const [attempt, setAttempt] = useState(0), [state, setState] = useState({ path: null, data: null, error: null, loading: true });
  useEffect(() => {
    if (!path) return;
    let current = true; const controller = new AbortController();
    setState({ path, data: null, error: null, loading: true });
    tvRequest(path, { signal: controller.signal, privateRequest }).then(data => {
      if (current) setState({ path, data: page ? pageData(data) : data, error: null, loading: false });
    }).catch(error => { if (current && error.name !== 'AbortError') setState({ path, data: null, error, loading: false }); });
    return () => { current = false; controller.abort(); };
  }, [path, attempt, page, privateRequest]);
  const reload = () => { setState({ path: null, data: null, error: null, loading: true }); setAttempt(n => n + 1); };
  return { ...(state.path === path ? state : { data: null, error: null, loading: Boolean(path) }), reload };
}

export function useAccountEpoch() {
  const [epoch, setEpoch] = useState(0);
  useEffect(() => {
    const reset = () => setEpoch(n => n + 1);
    const types = ['user-auth-changed', 'focus', 'pageshow', 'storage'];
    types.forEach(type => window.addEventListener(type, reset));
    return () => types.forEach(type => window.removeEventListener(type, reset));
  }, []);
  return epoch;
}

// Caller supplies the read operation. No private cache or automatic write retry.
export function usePrivateState(key, read) {
  const epoch = useAccountEpoch(), readRef = useRef(read), [attempt, setAttempt] = useState(0);
  readRef.current = read;
  const identity = `${key}:${epoch}:${attempt}`;
  const [state, setState] = useState({ identity: null, loading: true });
  useEffect(() => {
    let current = true; const controller = new AbortController();
    setState({ identity, loading: true });
    readRef.current(controller.signal).then(data => { if (current) setState({ identity, data, loading: false }); })
      .catch(error => { if (current && error.name !== 'AbortError') setState({ identity, error, loading: false }); });
    return () => { current = false; controller.abort(); };
  }, [identity]);
  return { ...(state.identity === identity ? state : { loading: true }), identity,
    reload: () => { setState({ identity: null, loading: true }); setAttempt(n => n + 1); } };
}
