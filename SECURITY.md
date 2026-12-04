# Security Policy

## Supported Version

| Branch | Status |
| --- | --- |
| `main` (v1.2.x) | Active |
| `< v1.0.0` | Unsupported |

## Built-in Application Controls

- **Password Security**: User credentials are salted and hashed with Werkzeug PBKDF2-SHA256 before persistence.
- **Role-Based Access Control**: Administrative, agent, hotel partner, and traveler routes enforce authentication and role guards (`@admin_required`, `@agent_required`, `@hotel_required`, `@traveler_required`).
- **Response Hardening**: Default responses attach `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, and `Referrer-Policy` headers alongside `HttpOnly` and `SameSite=Lax` session cookies.
- **Upload Allowlist**: Uploaded media passes extension filtering (`png`, `jpg`, `jpeg`, `webp`, `gif`), filename sanitization (`secure_filename`), and folder allowlisting.

## Reporting a Security Issue

Please report suspected vulnerabilities privately to `radhikathiriveedhi@gmail.com` with steps to reproduce and affected routes rather than posting exploit details publicly.
