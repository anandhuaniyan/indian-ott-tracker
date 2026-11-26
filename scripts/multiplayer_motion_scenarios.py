"""Deterministic loopback QA setups. Imported ONLY by games_local_preview.

Set up real game-engine states so browser actions can exercise rare effects.
No production imports this module; it never connects to production storage.
"""
import random
import secrets
import re
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi import HTTPException
from app.core.multiplayer import create_game

CASES={
    'colour-ai':'color-clash', 'colour-challenge-win':'color-clash',
    'colour-challenge-lose':'color-clash', 'colour-last-card':'color-clash',
    'chaos-counters':'reverse-chaos', 'chaos-specials':'reverse-chaos',
    'five-specials':'five-lines', 'five-sequence':'five-lines',
    'city-purchase':'property-empire', 'city-auction':'property-empire',
    'city-build':'property-empire', 'city-detention':'property-empire',
    'city-release':'property-empire',
}
def register_motion_scenarios(app, manager):
    @app.get('/__games_test__/motion', response_class=HTMLResponse)
    def controls(room: str | None = None):
        suffix=f'?room={room}' if room and re.fullmatch(r'[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{6}',room) else ''
        forms=''.join(f'<form method="post" action="/__games_test__/motion/{case}{suffix}"><button>{case}</button></form>' for case in CASES)
        return f'<h1>Disposable motion QA</h1><p>Real rules, isolated in-memory rooms. First player is user 1; second client is user 2. No production data.</p><p>Target room: {room if suffix else "new room"}</p>'+forms

    @app.post('/__games_test__/motion/{case}')
    async def scenario(case: str, room: str | None = None):
        if case not in CASES: raise HTTPException(404)
        key=CASES[case]
        previous=await manager.load_game(room) if room and re.fullmatch(r'[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{6}',room) else None
        if room and (not previous or previous.__class__ is not create_game(key,'ABC234','1').__class__): raise HTTPException(400,'Use a room for this game type.')
        code=room if previous else ''.join(secrets.choice('23456789ABCDEFGHJKLMNPQRSTUVWXYZ') for _ in range(6))
        game=create_game(key,code,'1');game.add_player('1','Local Player')
        bot=case in {'colour-ai','five-specials','five-sequence'} or case.startswith('city-')
        game.add_player('bot_motion' if bot else '2','Computer 1' if bot else 'Second Player',is_bot=bot)
        if case=='colour-ai': game.add_player('2','Second Player')
        game.start_game();game.action_sequence=(previous.action_sequence+10) if previous else 1;game.note('Deterministic local motion setup. Real moves follow normal rules.')
        other=game.players[1]['id']
        if key in {'color-clash','reverse-chaos'}:
            card=lambda value,color='Red':{'color':color,'value':value}
            game.discard_pile=[card('8')];game.current_color='Red';game.turn_index=0
            game.hands['1']=[card('4'),card('Reverse'),card('Skip'),card('Draw Two'),card('Wild','Wild'),card('Wild Draw Four','Wild'),card('1')]
            game.hands[other]=[card('6'),card('9','Blue'),card('5','Green')]
            if case=='colour-ai':
                game.hands['2']=[card('9'),card('3','Blue'),card('7','Yellow')]
            elif case.startswith('colour-challenge'):
                game.hands['1']=[card('Wild Draw Four','Wild'),card('4','Red' if case.endswith('win') else 'Blue')]
            elif case=='colour-last-card':game.hands['1']=[card('Skip'),card('4')]
            elif case=='chaos-counters':
                game.hands['1']=[card('Reverse Draw Two'),card('NO-U','Wild'),card('1'),card('Shield','Blue')]
                game.hands[other]=[card('NO-U','Wild'),card('Shield'),card('Mirror','Blue'),card('6')]
            elif case=='chaos-specials':game.hands['1']=[card('Reverse Skip'),card('Wild Power Reverse','Wild'),card('Wild Draw Four','Wild'),card('1')]
        elif key=='five-lines':
            suit=lambda value,name,special=None:{'value':value,'suit':name,'special':special}
            game.hands['1']=[suit('J','Hearts','one-eyed'),suit('J','Clubs','two-eyed'),suit('6','Hearts'),suit('9','Spades')]
            game.board[1][1]['chip']=game.teams[other]
            if case=='five-sequence':
                for x in range(1,5): game.board[0][x]['chip']=game.teams['1']
        else:
            game.balances['1']=2000
            if case in {'city-purchase','city-auction'}:
                game.positions['1']=1 if case=='city-purchase' else 6;game.state_subphase='BUY_DECISION'
            elif case=='city-build':
                game.properties={1:{'owner':'1','buildings':0,'mortgaged':False},3:{'owner':'1','buildings':0,'mortgaged':False}}
                game.state_subphase='END_TURN'
            elif case=='city-detention':
                random.seed(2);game.positions['1']=28 # Next roll is 1+1 -> Go To Jail.
            elif case=='city-release':
                game.positions['1']=10;game.jail_turns['1']=1
        await manager.save_game(game)
        if previous:
            await manager.broadcast_state(game)
            return RedirectResponse(f'/__games_test__/motion?room={code}',status_code=303)
        return RedirectResponse(f'/games/{key}?room={code}',status_code=303)
