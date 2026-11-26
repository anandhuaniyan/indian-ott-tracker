// Build-time switches follow the existing literal-string feature flag convention.
export const tvEnabled = () => import.meta.env.VITE_ENABLE_TV === 'true';
export const tvAccountEnabled = () => tvEnabled() && import.meta.env.VITE_ENABLE_TV_ACCOUNT === 'true';
