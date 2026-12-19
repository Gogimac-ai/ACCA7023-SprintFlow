# Security and operational notes

Before any public deployment:
- Set a strong, unique `SECRET_KEY` through a secret manager.
- Add CSRF protection to all state-changing forms.
- Enable secure, HTTP-only and SameSite cookies behind HTTPS.
- Use PostgreSQL and managed backups for persistent production data.
- Add rate limiting and login throttling.
- Validate all input and implement database migrations.
- Pin and regularly update dependencies; scan images and packages.
- Restrict metrics access where appropriate.
- Configure log retention, alert thresholds and incident procedures.

This project is intended for learning and demonstration, not production use without the above controls.
