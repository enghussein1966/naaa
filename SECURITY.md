# Security Guidelines

## Environment Variables and Secrets

All sensitive configuration should be stored in environment variables, never hardcoded in the source code:

- `JWT_SECRET` - Secret key for JWT token signing
- `VITE_SUPABASE_URL` - Supabase project URL
- `VITE_SUPABASE_ANON_KEY` - Supabase anonymous key
- `VITE_STRIPE_PUBLIC_KEY` - Stripe public key

## CORS Configuration

CORS policies are environment-specific:

- **Development**: Only allows `http://localhost:8080`
- **Production**: Configurable via `CORS_ORIGINS` environment variable

## HTTPS in Production

For production deployments, use a reverse proxy like Nginx or Caddy to handle TLS termination:

1. Configure your reverse proxy to handle HTTPS certificates
2. Set up proper HTTP to HTTPS redirects
3. Ensure all cookies are marked as secure in production

## Database Security

- Use parameterized queries to prevent SQL injection
- Implement proper authentication and authorization
- Use role-based access control (RBAC) where applicable
- Regularly update dependencies to patch security vulnerabilities

## Authentication Security

- Use strong password hashing (bcrypt)
- Implement proper session management
- Use secure, httpOnly cookies for session tokens
- Implement rate limiting for authentication endpoints
- Use JWT tokens with appropriate expiration times

## API Security

- Validate all input data
- Implement proper error handling that doesn't expose sensitive information
- Use API rate limiting to prevent abuse
- Implement proper logging for security events