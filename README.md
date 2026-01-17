# SaaS Starter

A complete, production-ready SaaS foundation with authentication, subscription billing, email notifications, and usage tracking.

## What It Does

- **Full Authentication**: Signup, login, logout, password reset
- **Stripe Subscriptions**: Free, Pro, and Enterprise plans with billing management
- **Email Integration**: SendGrid for transactional emails
- **Usage Tracking**: API call limits per subscription tier
- **User Dashboard**: Stats, activity, and quick actions
- **Settings & Billing**: Profile management and subscription controls
- **Demo Mode**: Works without any API keys configured

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        SaaS Starter                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │                    Landing Page                          │   │
│   │   • Hero section with value prop                        │   │
│   │   • Feature highlights                                  │   │
│   │   • Pricing table                                       │   │
│   └─────────────────────────────────────────────────────────┘   │
│                              │                                   │
│                              ▼                                   │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │                   Authentication                         │   │
│   │   ┌──────────┐  ┌──────────┐  ┌──────────────────┐      │   │
│   │   │  Signup  │  │  Login   │  │  Password Reset  │      │   │
│   │   └────┬─────┘  └────┬─────┘  └────────┬─────────┘      │   │
│   │        └─────────────┼─────────────────┘                 │   │
│   └──────────────────────┼──────────────────────────────────┘   │
│                          │                                       │
│                          ▼                                       │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │                    Dashboard                             │   │
│   │   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │   │
│   │   │   Stats     │  │  Settings   │  │   Billing   │     │   │
│   │   │  & Usage    │  │  & Profile  │  │  & Plans    │     │   │
│   │   └─────────────┘  └─────────────┘  └─────────────┘     │   │
│   └─────────────────────────────────────────────────────────┘   │
│                          │                                       │
│   ┌──────────────────────┼──────────────────────────────────┐   │
│   │                 Integrations                             │   │
│   │                                                          │   │
│   │   💳 Stripe         📧 SendGrid        🔐 Sessions       │   │
│   │   Subscriptions     Emails             Auth              │   │
│   │                                                          │   │
│   └─────────────────────────────────────────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Features

### Authentication
- Email/password signup and login
- Secure password hashing
- Session management with "remember me"
- Password reset via email
- Protected routes with login_required decorator

### Subscription Billing
| Plan | Price | API Calls | Features |
|------|-------|-----------|----------|
| Free | $0/mo | 100 | Basic features |
| Pro | $29/mo | 10,000 | All features, priority support |
| Enterprise | $99/mo | Unlimited | SLA, dedicated support |

### Usage Tracking
- API call counting per user
- Usage limits per subscription tier
- Visual progress bar on dashboard
- Activity log with timestamps

### Email Notifications
- Welcome email on signup
- Password reset emails
- Transactional email ready

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run (demo mode - no API keys needed)
python app.py

# Open http://localhost:5017
# Demo login: demo@example.com / demo1234
```

## Full Setup

1. Copy `.env.example` to `.env`
2. Add your API keys:
   - [Stripe](https://dashboard.stripe.com/apikeys) - Payment processing
   - [SendGrid](https://app.sendgrid.com/settings/api_keys) - Email delivery

## Routes

### Public Routes
| Route | Description |
|-------|-------------|
| `GET /` | Landing page |
| `GET /signup` | Registration form |
| `POST /signup` | Create account |
| `GET /login` | Login form |
| `POST /login` | Authenticate |
| `GET /logout` | Log out |
| `GET /forgot-password` | Reset request |
| `GET /reset-password/:token` | Set new password |

### Protected Routes (login required)
| Route | Description |
|-------|-------------|
| `GET /dashboard` | User dashboard |
| `GET /settings` | Profile & password |
| `GET /billing` | Subscription management |

### API Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/api/data` | GET | Example API with usage tracking |
| `/api/usage` | GET | Get usage statistics |
| `/api/upgrade` | POST | Upgrade subscription |
| `/api/cancel-subscription` | POST | Cancel subscription |
| `/api/status` | GET | API health check |
| `/webhooks/stripe` | POST | Stripe webhook handler |

## Project Structure

```
saas-starter/
├── app.py                 # Main Flask application
├── templates/
│   ├── base.html         # Base template
│   ├── landing.html      # Public landing page
│   ├── signup.html       # Registration
│   ├── login.html        # Login
│   ├── forgot_password.html
│   ├── reset_password.html
│   ├── dashboard.html    # User dashboard
│   ├── settings.html     # User settings
│   └── billing.html      # Subscription management
├── static/
│   └── style.css         # All styles
├── requirements.txt
├── .env.example
└── README.md
```

## Tech Stack

- **Backend**: Python, Flask
- **Auth**: Session-based with secure cookies
- **Payments**: Stripe (subscriptions, billing portal)
- **Email**: SendGrid (transactional emails)
- **Frontend**: Vanilla JS, responsive CSS
- **Storage**: In-memory (use PostgreSQL/MySQL in production)

## Production Considerations

1. **Database**: Replace in-memory storage with PostgreSQL
2. **Sessions**: Use Redis for session storage
3. **Security**: Add CSRF protection, rate limiting
4. **Monitoring**: Add logging and error tracking
5. **Deployment**: Use Gunicorn/uWSGI behind Nginx

## Why This Matters

This project demonstrates:
1. **Full-stack development** - Frontend, backend, integrations
2. **SaaS patterns** - Auth, billing, usage tracking
3. **Payment integration** - Stripe subscriptions
4. **User management** - Sessions, profiles, settings
5. **Production readiness** - Structure for real deployment

---

*Ship your SaaS faster.*
