import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db
from app.models import Destination, DestinationPlace


def import_from_json(filepath=None):
    """Idempotently imports destinations and sightseeing places from JSON."""
    if filepath is None:
        filepath = os.path.join(os.path.dirname(__file__), 'destinations_catalog.json')

    with open(filepath, 'r', encoding='utf-8') as f:
        records = json.load(f)

    app = create_app('development')
    with app.app_context():
        added = 0
        for item in records:
            existing = Destination.query.filter_by(name=item['name']).first()
            if existing:
                continue
            dest = Destination(
                name=item['name'],
                state=item['state'],
                country=item.get('country', 'India'),
                category=item.get('category', 'Nature'),
                best_time_to_visit=item.get('best_time_to_visit', 'October - March'),
                estimated_budget=float(item.get('estimated_budget', 15000.0)),
                image=item.get('image'),
                description=item['description'],
                is_popular=bool(item.get('is_popular', False)),
                is_recommended=bool(item.get('is_recommended', False)),
            )
            db.session.add(dest)
            db.session.flush()
            for p in item.get('places', []):
                db.session.add(DestinationPlace(
                    destination_id=dest.id,
                    place_name=p['place_name'],
                    description=p.get('description', ''),
                    timing=p.get('timing', '9:00 AM - 6:00 PM'),
                    entry_fee=float(p.get('entry_fee', 0.0)),
                ))
            added += 1
        db.session.commit()
        print(f"Imported {added} new destination(s).")


if __name__ == '__main__':
    import_from_json()
