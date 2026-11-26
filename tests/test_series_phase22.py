"""Synthetic HTTP filter/cursor contracts; no production or migration access."""
import pytest
from test_series_phase2 import series_db, seeded, client
from app.models.series import SeriesReleaseEvent


@pytest.mark.parametrize('changed',[
    {'language':'ml'}, {'country':'SG'}, {'provider':'fixture'}, {'genre':'series-mystery'},
    {'year':2025}, {'sort':'name'}, {'classification':'anime'},
])
def test_catalogue_cursor_rejects_changed_filter_scope(client,changed):
    first=client.get('/api/v1/series',params={'limit':1})
    assert first.status_code==200 and first.json()['next_cursor']
    assert client.get('/api/v1/series',params={'cursor':first.json()['next_cursor'],**changed}).status_code==422
    assert client.get('/api/v1/series',params=changed).status_code==200


@pytest.mark.parametrize('changed',[{'country':'SG'},{'from':'2027-01-01'},{'timezone':'UTC'},{'event_type':'STREAMING_RELEASE'}])
def test_calendar_cursor_rejects_changed_scope(client,seeded,changed):
    db=seeded['db']
    for n in range(3):
        db.add(SeriesReleaseEvent(subject_id=seeded['subject'].id,event_key=f'phase22:{n}',kind='EPISODE_AIR',country='ZZ',year=2026,month=12,day=31,precision='DAY',state='CONFIRMED',accepted_assertion_id=seeded['assertion'].id))
    db.commit()
    params={'from':'2026-12-31','to':'2027-01-02','limit':1,'country':'IN','timezone':'Asia/Kolkata','event_type':'EPISODE_AIR'}
    first=client.get('/api/v1/series/calendar',params=params)
    assert first.status_code==200 and first.json()['next_cursor']
    second=client.get('/api/v1/series/calendar',params={**params,'cursor':first.json()['next_cursor']})
    assert second.status_code==200 and second.json()['items'][0]['id']!=first.json()['items'][0]['id']
    assert client.get('/api/v1/series/calendar',params={**params,'cursor':first.json()['next_cursor'],**changed}).status_code==422
    fresh=client.get('/api/v1/series/calendar',params={**params,**changed})
    assert fresh.status_code==200
    if changed.get('event_type')=='STREAMING_RELEASE':assert fresh.json()['items']==[]
