import React from 'react';
import { NavLink } from 'react-router-dom';
import { tvEnabled } from './config';
import { tvSections } from './sections';
import './navigation.css';

export default function TvNavigation() {
  if (!tvEnabled()) return null;
  return <details className="tv-navigation"><summary>TV Series</summary><nav aria-label="TV series navigation" onClick={e=>{if(e.target.closest('a'))e.currentTarget.parentElement.open=false;}}>
    {tvSections.map(section=><NavLink key={section.path} to={section.path} end={section.end}>{section.label}</NavLink>)}
  </nav></details>;
}
