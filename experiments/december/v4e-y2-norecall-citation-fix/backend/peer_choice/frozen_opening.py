"""Reuse the 30 previously frozen opening decisions before any new natural-arm inference."""
import json

from .engine import digest

SOURCE_RUN = 'natural30-required-deadline-five-day-s42'
OPENING_SHA256 = '8ec55a41c5fa4ae4a3749f633fa0196a17a0a182647eb12bdad49cd2d87d2d7f'


def opening_package(data):
    states = {s['actor']: s['state'] for s in data['snapshots']
              if s['state'].get('private_opening', {}).get('event') == s['event']}
    if data['config']['run_id'] != SOURCE_RUN or len(states) != 30 or digest(states) != OPENING_SHA256:
        raise ValueError('Archived formal opening mismatch')
    ids = {s['private_opening']['event'] for s in states.values()}
    calls = {c['context_hash']: c for c in data['calls'] if c['event'] in ids}
    if len(calls) != len(states):
        raise ValueError('Incomplete captured openings')
    return dict(source=SOURCE_RUN, opening_sha256=OPENING_SHA256, calls=calls)


def with_frozen_openings(model, package):
    if package['source'] != SOURCE_RUN or package['opening_sha256'] != OPENING_SHA256:
        raise ValueError('Unexpected formal opening package')

    def respond(request):
        if json.loads(request['messages'][1]['content'])['task'] != 'private_opening':
            return model(request)
        call = package['calls'][digest(request)]
        if call['usage']['request_context'] != request:
            raise ValueError('Captured opening inputs differ')
        usage = dict(call['usage'], frozen_opening_from=SOURCE_RUN)
        return call['response'], usage, 0.0

    return respond
