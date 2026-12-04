"""
TripMate Platform Verification & Health Probe
Validates application factory setup, registered blueprints, database schema,
public pages, and JSON APIs using isolated in-memory testing configuration.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db


def verify_platform():
    print("=" * 64)
    print("         TRIPMATE TRAVEL MANAGEMENT PLATFORM HEALTH CHECK       ")
    print("=" * 64)

    app = create_app('testing')
    client = app.test_client()

    with app.app_context():
        db.create_all()
        try:
            blueprints = sorted(app.blueprints.keys())
            print(f"[1/3] Registered {len(blueprints)} blueprints: {', '.join(blueprints)}")

            public_routes = [
                '/',
                '/about',
                '/contact',
                '/health',
                '/destinations/',
                '/destinations/api/list',
                '/destinations/api/popular',
                '/packages/',
                '/packages/api/list',
                '/hotels/',
                '/hotels/api/list',
                '/transportation/',
                '/transportation/api/list',
                '/reviews/',
                '/reviews/api/summary',
            ]
            print("[2/3] Probing public pages & JSON APIs...")
            for route in public_routes:
                res = client.get(route)
                assert res.status_code == 200, f"Expected HTTP 200 for {route}, got {res.status_code}"
                assert res.headers.get('X-Content-Type-Options') == 'nosniff'
                print(f"  - {route:<30} [HTTP {res.status_code}] OK")

            health = client.get('/health').get_json()
            assert health.get('status') == 'ok'
            print(f"[3/3] Health payload verified: {health}")
            print("=" * 64)
            print("        ALL TRIPMATE SYSTEM CHECKS PASSED CLEANLY              ")
            print("=" * 64)
        finally:
            db.session.remove()
            db.drop_all()


if __name__ == '__main__':
    verify_platform()
