"""Race two local returns against a held game seat during live movement and fire."""
from argparse import ArgumentParser
import asyncio
from contextlib import AsyncExitStack
from itertools import product
import json
from math import hypot
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cornerrun_wss import ROOT, capture

TEAMS = ['cyan', 'amber']
TESTS = ['sprint', 'jump', 'reload', 'delayed']
SCHEDULE = list(product((5, 8), TEAMS, TESTS))
WORLD = 'yerevan'


async def matrix(w, url, tls, cookies, server, receipt):
    from lastseat_rooms import Match
    from websockets.exceptions import ConnectionClosed

    class Race(Match):
        async def connect(self, i, count, plain, previous=None):
            path = f'/ws/{self.room}?name=Runner{i}&world={WORLD}&size={count//2}&gameMode=casual'
            protocols = []
            if previous:
                protocols = ['py-return.v1.' + previous['returnProof']]
                path += '&preferredTeam=' + previous['team']
            peer = await self.stack.enter_async_context(w.async_connect(
                'wss' + url[5:] + path, origin=url, ssl=tls, proxy=None,
                subprotocols=protocols, additional_headers={'Cookie': self.accounts[i]},
                compression=None if plain else 'deflate', open_timeout=8, close_timeout=2, max_queue=128))
            compressed = 'permessage-deflate' in peer.response.headers.get('Sec-WebSocket-Extensions', '')
            assert compressed != plain
            try:
                first = json.loads(await asyncio.wait_for(peer.recv(), 8))
            except ConnectionClosed as end:
                assert previous and end.rcvd and end.rcvd.code == 1008
                assert end.rcvd.reason == 'This return is no longer available.'
                return None
            assert first['type'] == 'welcome' and first['mapRevision'] == self.revision
            assert first['team'] == TEAMS[i % 2] and first['room'] == self.room
            assert first['returnWindowSeconds'] == 30 and first['returnProof']
            assert first['returned'] == bool(previous)
            if previous:
                assert first['id'] == previous['id'] and first['returnProof'] != previous['returnProof']
            return peer, first

        def follow(self, i, peer, welcome):
            self.peers[i] = peer
            self.welcome[i] = welcome
            self.readers[i] = asyncio.create_task(self.watch(i, peer))

        async def same_roster(self, held):
            seats = self.roster()
            await self.wait('roster', lambda i, s:
                            s['phase'] == 'playing' and s['heldCount'] == held and
                            {p['id']: p['team'] for p in s['players']} == seats)

        async def run(self, size, team, case):
            count, actor = 2 * size, TEAMS.index(team)
            for i in range(count):
                self.follow(i, *await self.connect(i, count, i >= count - 2))
            await self.same_roster(0)
            identity = self.identity()
            await self.wait('ready', lambda i, s: all(p['weaponReady'] for p in s['players']))
            previous = self.welcome[actor]

            def own(state):
                return self.player(actor, state)

            def now():
                return self.current[actor]['inputTimeMs']

            async def command(kind, stamp):
                p = own(self.current[actor])
                fields = dict(seenSpawn=p['spawnSequence'], seenTimeMs=stamp)
                if kind == 'input':
                    fields.update(yaw=p['yaw'], forward=1, strafe=0, sprint=True, crouch=False)
                if kind == 'pulse':
                    fields.update(seenSlot=p['activeSlot'], seenEquip=p['equipSequence'])
                await self.send([actor], kind, **fields)

            if case in ('sprint', 'jump'):
                start = now()
                await command('input', start)
                await self.wait('stride', lambda i, s: s['inputTimeMs'] >= start+200 and own(s)['sprinting'])
                if case == 'jump':
                    await command('jump', now())
                    await self.wait('airborne', lambda i, s: not own(s)['grounded'])
            elif case == 'reload':
                await command('pulse', now())
                await self.send([actor], 'reload')
                await self.wait('reloading', lambda i, s: own(s)['longAmmo']['reloading'])

            sent = now()
            before = own(self.current[actor])
            await self.drop([actor], 'transport' if team == 'cyan' else 'tab')
            await self.same_roster(1)
            if case != 'delayed':
                await self.wait('held', lambda i, s: s['inputTimeMs'] >= sent + 750)
            # Leave both teams a private marker. The last two members use
            # plain frames and include one observer of each team.
            await self.mark([2, 3])

            async def attempt(plain):
                channel = await self.connect(actor, count, plain, previous)
                if channel is None:
                    return None
                peer, welcome = channel
                first = json.loads(await asyncio.wait_for(peer.recv(), 8))
                assert first['type'] == 'state' and first['mapRevision'] == self.revision
                assert first['phase'] == 'playing' and first['activeCount'] == count and not first['heldCount']
                assert first['roundId'] == identity[1] and first['matchId'] == identity[0]
                return peer, welcome, first, plain

            results = await asyncio.gather(attempt(False), attempt(True), self.volley(sorted(self.peers)))
            winner, = [outcome for outcome in results[:2] if outcome]
            peer, welcome, state, plain = winner
            self.follow(actor, peer, welcome)
            self.current[actor] = state
            first = own(state)
            for field in ('id', 'team', 'hp', 'spawnSequence', 'activeSlot', 'equipSequence', 'pulseSequence'):
                assert first[field] == before[field]
            assert not (first['sprinting'] or first['crouching'] or first['longAmmo']['reloading'])
            assert first['longAmmo']['loaded'] == before['longAmmo']['loaded']
            assert first['longAmmo']['reserve'] == before['longAmmo']['reserve']
            restored = state['inputTimeMs']
            if case == 'delayed':
                # Try real inputs recorded just before the disconnect. They
                # have the correct life, weapon and an age below the usual TTL.
                assert 0 < restored - sent < 500
                for kind in ('input', 'jump', 'pulse'):
                    await command(kind, sent)
            await self.same_roster(0)
            assert self.identity() == identity
            for i, s in self.current.items():
                assert [m['sourceId'] for m in s['teamPings']] == [self.welcome[2+i%2]['id']]
            await self.wait('settle', lambda i, s: s['inputTimeMs'] >= restored + 900 and own(s)['grounded'])
            settled = own(self.current[actor])
            drift = round(1000 * hypot(first['x'] - settled['x'], first['z'] - settled['z']))
            shots = settled['pulseSequence'] - first['pulseSequence']
            landings = settled['landingSequence'] - first['landingSequence']
            assert settled['longAmmo']['loaded'] == first['longAmmo']['loaded'] - shots
            assert not settled['sprinting'] and not settled['crouching']
            # The same commands based on the returned player's current state
            # must work once and reach all observers.
            stamp = now()
            for kind in ('input', 'jump', 'pulse'):
                await command(kind, stamp)
            await self.wait('fresh commands', lambda i, s:
                            own(s)['pulseSequence'] == settled['pulseSequence'] + 1 and
                            not own(s)['grounded'] and own(s)['sprinting'] and
                            own(s)['longAmmo']['loaded'] == settled['longAmmo']['loaded'] - 1)
            assert self.identity() == identity and min(self.private[:count]) > 0
            return dict(size=size, team=team, case=case, revision=self.revision, plainWinner=plain,
                        returned=1, refused=1, gapMs=restored-sent, driftMm=drift,
                        shots=shots, landings=landings, observers=count,
                        frames=sum(self.states[:count]), privateFrames=sum(self.private[:count]))

    rows = []
    for index, (size, team, case) in enumerate(SCHEDULE):
        async with AsyncExitStack() as stack:
            race = Race(stack, url, f'RACE-{index}', WORLD, receipt['worlds'][WORLD], cookies)
            try:
                row = await race.run(size, team, case)
                print(size, team, case, 'gap', row['gapMs'], 'drift', row['driftMm'],
                      'shots', row['shots'], 'landings', row['landings'], flush=True)
                rows.append(row)
            finally:
                for t in race.readers.values():
                    t.cancel()
                await asyncio.gather(*race.readers.values(), return_exceptions=True)
    return rows


def verify(data, receipt):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    checkpoint = data['checkpoint']
    assert checkpoint in ('seatclock', 'returnrace', 'playagain', 'stillaim', 'shiftfire', 'lastshot', 'mixedfire', 'marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch')
    reference = checkpoint == 'seatclock'
    assert data['commit'] == receipt['commit'] and data['archive'] == receipt['sha256']
    assert data['server'] == receipt['serverSha256'] and receipt['internalOnly']
    assert data['loopbackOnly'] and data['wss'] and data['installationUnchanged']
    rows = data['rows']
    assert [(r['size'], r['team'], r['case']) for r in rows] == SCHEDULE
    for row in rows:
        case = row['case']
        assert row['revision'] == receipt['worlds'][WORLD]
        assert row['returned'] == row['refused'] == 1
        assert type(row['plainWinner']) is bool
        assert row['observers'] == 2 * row['size']
        assert row['frames'] > row['privateFrames'] >= row['observers']
        if case == 'delayed':
            assert 0 < row['gapMs'] < 500
        else:
            assert 750 <= row['gapMs'] < 30000
        assert row['shots'] == int(reference and case == 'delayed')
        assert row['landings'] == int(case == 'jump' or (reference and case == 'delayed'))
        assert row['driftMm'] > 0 if reference else row['driftMm'] == 0
    return dict(rooms=len(rows), returned=sum(r['returned'] for r in rows),
                refused=sum(r['refused'] for r in rows), seats=sum(r['observers'] for r in rows),
                staleShots=sum(r['shots'] for r in rows), plainWinners=sum(r['plainWinner'] for r in rows),
                maxDriftMm=max(r['driftMm'] for r in rows))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('archive_folder', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--checkpoint', choices=('seatclock', 'returnrace', 'playagain', 'stillaim', 'shiftfire', 'lastshot', 'mixedfire', 'marchline', 'glassrun', 'lockstep', 'firstdraw', 'drawclock', 'entryfire', 'lightpass', 'linewatch'), default='returnrace')
    args = parser.parse_args()
    if not __debug__ or args.output.exists():
        parser.error('Enable assertions and supply a new output file')
    report = capture(args.archive_folder.resolve(), args.checkpoint, scenario=matrix)
    del report['columns']
    print(verify(report, json.loads((ROOT/args.checkpoint/'internal-server.json').read_bytes())))
    with args.output.open('x', encoding='utf8', newline='\n') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
