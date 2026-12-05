"""Start the fraud-detection dashboard for the eight ML projects and open it in the browser.

  python run_dashboards.py                         # all eight datasets on http://127.0.0.1:8050/
  python run_dashboards.py --dataset baf           # one dataset (repeat --dataset for more)
  python run_dashboards.py --port 8060 --no-browser

Run it from the repository root with the fraudsuite environment active (environment.yml);
Start_Dashboard.cmd does this on Windows. The server is ml_core/app.py: the dashboard page, the
prediction API (/predict/<dataset>) and its documentation at /docs. Stop it with Ctrl+C.
python projects/<dataset>/app.py serves a single project in the same way.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import threading
import webbrowser

REPO = Path(__file__).resolve().parent
DATASETS = list(json.loads((REPO / 'configs' / 'datasets_registry.json').read_text(encoding='utf-8')))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dataset', action='append', choices=DATASETS, help='serve only this dataset (repeatable)')
    parser.add_argument('--host', default='127.0.0.1', help='default 127.0.0.1 (this computer only)')
    parser.add_argument('--port', type=int, default=8050)
    parser.add_argument('--no-browser', action='store_true', help='do not open the browser')
    args = parser.parse_args(argv)
    if args.dataset:
        os.environ['FRAUD_SUITE_DATASETS'] = ','.join(args.dataset)   # read by ml_core/utils/runtime.py

    import uvicorn   # imported here so --help works without the environment
    # Loaded by file path, like projects/<dataset>/app.py, so the module cannot be confused with another app.py.
    spec = importlib.util.spec_from_file_location('ml_core_app', REPO / 'ml_core' / 'app.py')
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)

    url = f'http://{args.host}:{args.port}/'
    print(f'Serving {", ".join(args.dataset or DATASETS)} at {url} (API documentation: {url}docs)')
    if not args.no_browser:
        threading.Timer(1.5, webbrowser.open, [url]).start()   # give the server a moment to start
    uvicorn.run(shared.app, host=args.host, port=args.port)


if __name__ == '__main__':
    main()
