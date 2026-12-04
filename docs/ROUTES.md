# TripMate Routes & API Reference

| Blueprint | Prefix | Key Endpoints | Role Access |
|---|---|---|---|
| `public` | `/` | `/`, `/about`, `/contact`, `/health` | Public |
| `auth` | `/auth` | `/login`, `/register`, `/logout`, `/demo-login/<role>` | Public / Auth |
| `destinations` | `/destinations` | `/`, `/<id>`, `/category/<name>`, `/api/list` | Public |
| `packages` | `/packages` | `/`, `/<id>`, `/<id>/book`, `/api/list` | Public / Login |
| `itinerary` | `/itinerary` | `/`, `/create`, `/<id>`, `/<id>/edit`, `/activity/<id>/toggle` | Traveler |
| `bookings` | `/bookings` | `/`, `/<id>`, `/<id>/pdf`, `/<id>/cancel` | Login |
| `hotels` | `/hotels` | `/`, `/<id>`, `/rooms/<id>/book`, `/dashboard`, `/properties` | Public / Hotel |
| `transportation` | `/transportation` | `/`, `/<id>`, `/<id>/book` | Public / Login |
| `budget` | `/budget` | `/dashboard`, `/trips/<id>/expenses`, `/trips/<id>/pdf` | Traveler |
| `reviews` | `/reviews` | `/`, `/add` | Public / Login |
| `agents` | `/agents` | `/dashboard`, `/packages`, `/bookings`, `/earnings` | Agent |
| `admin` | `/admin` | `/dashboard`, `/users`, `/destinations`, `/analytics`, `/reviews` | Admin |

## JSON API Endpoints
- `GET /destinations/api/list` & `GET /destinations/api/popular`
- `GET /packages/api/list` & `GET /packages/api/<id>`
- `GET /hotels/api/list`
- `GET /transportation/api/list`
- `GET /traveler/api/summary`
- `GET /itinerary/<trip_id>/summary`
- `GET /destinations/api/list?category=<name>`
- `GET /notifications/api/unread-count`
- `GET /reviews/api/summary`
- `GET /budget/api/trips/<trip_id>/summary`
