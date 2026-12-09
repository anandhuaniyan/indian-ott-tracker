import React from 'react';
import {Link,Route,Routes,useParams} from 'react-router-dom';
import Catalogue from './Catalogue';
import Calendar from './Calendar';
import {SeriesDetail,SeasonDetail,SeasonList,EpisodeDetail} from './Details';
import WatchlistPage from './Account';
import {TvFrame} from './components';
import './tv.css';
import {TvRouteFocus} from './accessibility';

const HubPage = React.lazy(() => import('../../pages/HubPage'));

function SeriesRouteSwitch() {
  const { id } = useParams();
  if (id && id.includes('-on-')) {
    return <HubPage mediaType="series" />;
  }
  return <SeriesDetail />;
}

export default function TvApp({mode='series'}) {
  if(mode==='anime')return <Catalogue key="anime" mode="anime"/>;
  if(mode==='account')return <WatchlistPage/>;
  return <><TvRouteFocus/><Routes><Route index element={<Catalogue/>}/><Route path="discover" element={<Catalogue key="discover" mode="discover"/>}/><Route path="ott" element={<Catalogue key="ott" mode="ott"/>}/><Route path="web" element={<Catalogue key="web" mode="web"/>}/><Route path="calendar" element={<Calendar/>}/><Route path="calendar/:period" element={<Calendar/>}/>
    <Route path=":id" element={<SeriesRouteSwitch/>}/><Route path=":id/seasons" element={<SeasonList/>}/><Route path=":id/seasons/:seasonNumber" element={<SeasonDetail/>}/><Route path=":id/seasons/:seasonNumber/episodes/:episodeNumber" element={<EpisodeDetail/>}/>
    <Route path="*" element={<TvFrame title="Series page not found"><h1>Series page not found</h1><Link to="/series">Browse series</Link></TvFrame>}/></Routes></>;
}
