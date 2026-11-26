// @vitest-environment jsdom
import React from 'react';
import {cleanup,render,screen} from '@testing-library/react';
import {afterEach,expect,it} from 'vitest';
import {AvailabilityPanel} from './components';
import {availability} from './test/fixtures';
afterEach(cleanup);
for(const [status,label] of [['available_now','Available Now'],['coming_soon','Upcoming'],['expired','Expired'],['unknown','Unknown availability']])it(`canonical ${status} controls labels and links`,()=>{
 const data={...availability,availability_status:status,state:status==='available_now'?'PRESENT':'UNKNOWN',offers:availability.offers.map(o=>({...o,availability_status:status,recorded_state:'PRESENT',state:status==='available_now'?'PRESENT':'UNKNOWN'}))};
 render(<AvailabilityPanel data={data}/>);expect(screen.getByText(`Current availability: ${label}`)).toBeInTheDocument();expect(screen.queryByText(/Recorded present/)).not.toBeInTheDocument();
 if(status==='available_now')expect(screen.getByRole('link',{name:/View supplied listing/})).toHaveAttribute('href',availability.offers[0].watch_url);else expect(screen.queryByRole('link')).not.toBeInTheDocument();
});
it('canonical unknown fails closed even if legacy raw state/link are PRESENT',()=>{
 render(<AvailabilityPanel data={{...availability,availability_status:'unknown'}}/>);expect(screen.queryByRole('link')).not.toBeInTheDocument();expect(screen.queryByText(/Recorded present/)).not.toBeInTheDocument();
});
it('upcoming schedule without an observed offer does not invent a provider or link',()=>{
 render(<AvailabilityPanel data={{country:'SG',coverage:'SERIES_ONLY',availability_status:'coming_soon',offers:[]}}/>);expect(screen.getByText('SG')).toBeInTheDocument();expect(screen.getByText('Current availability: Upcoming')).toBeInTheDocument();expect(screen.queryByRole('link')).not.toBeInTheDocument();expect(screen.queryByText('Fixture Streaming')).not.toBeInTheDocument();
});
it('legacy synthetic response remains compatible without canonical fields',()=>{
 render(<AvailabilityPanel data={availability}/>);expect(screen.getByText(/Recorded present/)).toBeInTheDocument();expect(screen.getByRole('link',{name:/View supplied listing/})).toBeInTheDocument();
});
