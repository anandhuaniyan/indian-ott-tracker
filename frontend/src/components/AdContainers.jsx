import React from 'react';
import { useLocation } from 'react-router-dom';
import { preparedAdvertisingLayout } from '../services/advertising';

// Replace an existing wrapper; no extra nesting or styles. Targeting only.
export function MonetizableContent({ as: requestedTag = 'article', decision, className = '', children }) {
  const route = useLocation();
  const Tag = ['article', 'section', 'div'].includes(requestedTag) ? requestedTag : 'article';
  const prepared = preparedAdvertisingLayout(route, decision);
  const classes = [className, prepared && 'journey-editorial-content'].filter(Boolean).join(' ');
  return <Tag className={classes || undefined}>{children}</Tag>;
}
// No approved placement profiles or vendor lifecycle exist yet. Always inert.
export function AdPlacementBoundary() { return null; }
