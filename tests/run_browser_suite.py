"""Run every browser script against the local atlas and report pass/fail.

Usage:
    python -m http.server 8001 --bind 127.0.0.1 --directory atlas   # in one shell
    python tests/run_browser_suite.py http://127.0.0.1:8001          # in another

The scripts share `tests/harness.py` for the browser, the viewport and the
error capture, so this runner only has to say which ones to run.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8001'

SCRIPTS = [
    'audit_smoke.py', 'browser_smoke.py', 'cross_era_smoke.py', 'cultures_review_smoke.py',
    'deep_time_smoke.py', 'device_check_smoke.py', 'events_smoke.py', 'focus_ranking_smoke.py',
    'inferred_reach_e2e.py', 'local_startup_e2e.py', 'modern_coverage_e2e.py', 'religion_smoke.py',
    'review_polish_smoke.py', 'subyear_spread_e2e.py', 'technology_journey_e2e.py',
    'technology_regions_smoke.py', 'trade_routes_e2e.py', 'ui_accessibility_smoke.py',
    'url_writes_smoke.py', 'h3_pilot_smoke.py', 'technology_components_e2e.py', 'followup_research_e2e.py',
    'local_inspection_e2e.py',
    'technology_context_e2e.py',
    'institutional_history_e2e.py',
    'production_provenance_e2e.py',
    'help_e2e.py',
    'crop_activity_e2e.py',
    'historical_farming_e2e.py',
    'diffusion_e2e.py',
]

failed = []
for name in SCRIPTS:
    proc = subprocess.run([str(PY), str(ROOT / 'tests' / name), URL],
                          capture_output=True, text=True, timeout=900)
    status = 'PASS' if proc.returncode == 0 else 'FAIL'
    print(f'{status}  {name}', flush=True)
    if proc.returncode != 0:
        failed.append(name)
        tail = (proc.stderr or proc.stdout).strip().splitlines()[-14:]
        print('\n'.join('      ' + line for line in tail), flush=True)

print(f'\n{len(SCRIPTS) - len(failed)}/{len(SCRIPTS)} passed')
if failed:
    print('failed: ' + ', '.join(failed))
sys.exit(1 if failed else 0)
