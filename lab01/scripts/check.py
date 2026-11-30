import json
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

def get(url):
    with urlopen(url, timeout=10) as response:
        return json.load(response)

def query(expression):
    return get('http://prometheus:9090/api/v1/query?' + urlencode({'query': expression}))['data']['result']

expected = int(sys.argv[1]) if len(sys.argv) > 1 else 0
for attempt in range(30):
    try:
        assert get('http://grafana:3000/api/health')['database'] == 'ok'
        result = query('nextcloud_maintenance')
        assert len(result) == 1 and float(result[0]['value'][1]) == expected
        result = query('nextcloud_healthy')
        assert len(result) == 1 and float(result[0]['value'][1]) == 1 - expected
        result = query('up{job="nextcloud"}')
        assert len(result) == 1 and float(result[0]['value'][1]) == 1
        logs = get('http://loki:3100/loki/api/v1/query_range?' + urlencode({'query': '{job="nextcloud_logs"} |= "lab01: logging pipeline check"', 'limit': 10}))
        assert any(stream['values'] for stream in logs['data']['result'])
        print(f'PASS: Grafana, exporter, Prometheus, maintenance={expected}, Nextcloud log in Loki')
        break
    except Exception as error:
        if attempt == 29:
            raise RuntimeError('Monitoring checks did not pass within the timeout') from error
        time.sleep(3)
