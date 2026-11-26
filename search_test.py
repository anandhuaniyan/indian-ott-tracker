import requests, json, time, statistics, urllib.parse
from datetime import datetime

BASE = 'http://127.0.0.1:8000'

def run_search_tests():
    tests = ['aveshm', 'drishym', 'premaluu', 'manjumal boys', 'a', 'aa', 'abc', 'xyz', 'malayalam', 'tamil']
    results = {}
    for q in tests:
        try:
            r = requests.get(f'{BASE}/api/v1/search', params={'q': q}, timeout=15)
            data = r.json()
            movies = data.get('movies', {})
            people = data.get('people', {})
            results[q] = {
                'status': r.status_code,
                'movie_total': movies.get('total', 0),
                'movie_items': len(movies.get('items', [])),
                'people_total': people.get('total', 0),
                'people_items': len(people.get('items', [])),
            }
            print(f'Normal Search | q={q!r} | Status={r.status_code} | Movies={movies.get("total",0)} | People={people.get("total",0)}')
        except Exception as e:
            results[q] = {'status': 'ERROR', 'error': str(e)}
            print(f'Normal Search | q={q!r} | ERROR: {e}')
    return results

def run_deep_search_tests():
    tests = ['aveshm', 'drishym', 'premaluu', 'manjumal boys']
    results = {}
    for q in tests:
        try:
            r = requests.get(f'{BASE}/api/v1/deep-search/movies', params={'q': q}, timeout=30)
            data = r.json() if r.status_code == 200 else r.text[:200]
            if isinstance(data, dict):
                results[q] = {'status': r.status_code, 'keys': list(data.keys()), 'results_count': len(data.get('results', []))}
                print(f'Deep Search | q={q!r} | Status={r.status_code} | Keys={list(data.keys())[:5]}')
            else:
                results[q] = {'status': r.status_code, 'response': str(data)[:200]}
                print(f'Deep Search | q={q!r} | Status={r.status_code} | Response: {data[:200]}')
        except Exception as e:
            results[q] = {'status': 'ERROR', 'error': str(e)}
            print(f'Deep Search | q={q!r} | ERROR: {e}')
    return results

def measure_latency():
    queries = ['aveshm', 'drishym', 'manjumal boys', 'a']
    latencies = []
    for q in queries:
        for _ in range(5):
            start = time.perf_counter()
            try:
                r = requests.get(f'{BASE}/api/v1/search', params={'q': q}, timeout=15)
                elapsed = (time.perf_counter() - start) * 1000
                latencies.append({'query': q, 'latency_ms': round(elapsed, 1), 'status': r.status_code})
            except Exception as e:
                latencies.append({'query': q, 'latency_ms': 0, 'status': 'ERROR'})
    return latencies

def test_unicode():
    tests = {'hindi': 'हिंदी', 'tamil': 'தமிழ்', 'malayalam': 'മലയാളം', 'telugu': 'తెలుగు'}
    results = {}
    for lang, term in tests.items():
        try:
            r = requests.get(f'{BASE}/api/v1/search', params={'q': term}, timeout=15)
            data = r.json()
            movies = data.get('movies', {})
            people = data.get('people', {})
            results[lang] = {
                'status': r.status_code,
                'movie_total': movies.get('total', 0),
                'people_total': people.get('total', 0),
            }
            print(f'Unicode Search | {lang} ({term!r}) | Status={r.status_code} | Movies={movies.get("total",0)} | People={people.get("total",0)}')
        except Exception as e:
            results[lang] = {'status': 'ERROR', 'error': str(e)}
            print(f'Unicode Search | {lang} | ERROR: {e}')
    return results

print('=== NORMAL SEARCH TESTS ===')
normal_results = run_search_tests()

print()
print('=== DEEP SEARCH TESTS ===')
deep_results = run_deep_search_tests()

print()
print('=== UNICODE SEARCH TESTS ===')
unicode_results = test_unicode()

print()
print('=== LATENCY MEASUREMENT (5 runs per query) ===')
latencies = measure_latency()
for l in latencies:
    print(f'  q={l["query"]!r} | {l["latency_ms"]}ms | {l["status"]}')

times = [l['latency_ms'] for l in latencies if l['latency_ms'] > 0]
if times:
    print(f'\nLatency Summary:')
    print(f'  Median: {round(statistics.median(times), 1)}ms')
    print(f'  P95: {round(sorted(times)[int(len(times)*0.95)-1] if len(times) > 1 else sorted(times)[0], 1)}ms')
    print(f'  Min: {round(min(times), 1)}ms')
    print(f'  Max: {round(max(times), 1)}ms')
    print(f'  Mean: {round(statistics.mean(times), 1)}ms')

output = {
    'normal_search': normal_results,
    'deep_search': deep_results,
    'unicode_search': unicode_results,
    'latencies': latencies,
}
with open('search_test_results.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2, ensure_ascii=False, default=str)
print('\nResults saved to search_test_results.json')
