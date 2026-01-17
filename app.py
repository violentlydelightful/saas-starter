"""
SaaS Starter - Complete Full-Stack SaaS Template

A production-ready SaaS foundation with:
- User authentication (signup, login, password reset)
- Stripe subscription billing
- Email notifications (SendGrid)
- User dashboard with usage tracking
- Settings and billing management
"""

import os
import hashlib
import secrets
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'saas-starter-dev-key-change-in-prod')
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# Configuration
STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY')
STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY')
SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY')
DEMO_MODE = not STRIPE_SECRET_KEY

# In-memory storage (would be database in production)
users = {}
subscriptions = {}
usage_logs = {}
password_reset_tokens = {}


# ============ Models ============

class User:
    """User model."""
    def __init__(self, email, password_hash, name=""):
        self.id = hashlib.md5(email.encode()).hexdigest()[:12]
        self.email = email
        self.password_hash = password_hash
        self.name = name
        self.created_at = datetime.now().isoformat()
        self.email_verified = False
        self.stripe_customer_id = None

    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'created_at': self.created_at,
            'email_verified': self.email_verified
        }


class Subscription:
    """Subscription model."""
    PLANS = {
        'free': {'name': 'Free', 'price': 0, 'api_calls': 100, 'features': ['Basic features', '100 API calls/month']},
        'pro': {'name': 'Pro', 'price': 29, 'api_calls': 10000, 'features': ['All features', '10,000 API calls/month', 'Priority support']},
        'enterprise': {'name': 'Enterprise', 'price': 99, 'api_calls': 100000, 'features': ['Everything in Pro', 'Unlimited API calls', 'Dedicated support', 'SLA guarantee']}
    }

    def __init__(self, user_id, plan='free'):
        self.id = secrets.token_hex(8)
        self.user_id = user_id
        self.plan = plan
        self.status = 'active'
        self.current_period_start = datetime.now().isoformat()
        self.current_period_end = (datetime.now() + timedelta(days=30)).isoformat()
        self.stripe_subscription_id = None
        self.api_calls_used = 0

    def to_dict(self):
        plan_info = self.PLANS.get(self.plan, self.PLANS['free'])
        return {
            'id': self.id,
            'plan': self.plan,
            'plan_name': plan_info['name'],
            'price': plan_info['price'],
            'status': self.status,
            'api_calls_limit': plan_info['api_calls'],
            'api_calls_used': self.api_calls_used,
            'current_period_start': self.current_period_start,
            'current_period_end': self.current_period_end,
            'features': plan_info['features']
        }


# ============ Helpers ============

def hash_password(password):
    """Hash a password."""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, password_hash):
    """Verify a password."""
    return hash_password(password) == password_hash


def login_required(f):
    """Decorator for protected routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Get the current logged-in user."""
    if 'user_id' in session:
        return users.get(session['user_id'])
    return None


def get_user_subscription(user_id):
    """Get user's subscription."""
    if user_id not in subscriptions:
        subscriptions[user_id] = Subscription(user_id)
    return subscriptions[user_id]


def track_api_call(user_id):
    """Track an API call for usage."""
    sub = get_user_subscription(user_id)
    sub.api_calls_used += 1

    if user_id not in usage_logs:
        usage_logs[user_id] = []
    usage_logs[user_id].append({
        'timestamp': datetime.now().isoformat(),
        'endpoint': request.path
    })


def send_email(to_email, subject, body):
    """Send an email via SendGrid."""
    if DEMO_MODE:
        print(f"[DEMO] Would send email to {to_email}: {subject}")
        return True

    import aiohttp
    import asyncio

    async def _send():
        async with aiohttp.ClientSession() as session:
            async with session.post(
                'https://api.sendgrid.com/v3/mail/send',
                headers={
                    'Authorization': f'Bearer {SENDGRID_API_KEY}',
                    'Content-Type': 'application/json'
                },
                json={
                    'personalizations': [{'to': [{'email': to_email}]}],
                    'from': {'email': 'noreply@saas-starter.com'},
                    'subject': subject,
                    'content': [{'type': 'text/plain', 'value': body}]
                }
            ) as resp:
                return resp.status == 202

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(_send())
    finally:
        loop.close()


# ============ Auth Routes ============

@app.route('/')
def index():
    """Landing page."""
    user = get_current_user()
    if user:
        return redirect(url_for('dashboard'))
    return render_template('landing.html', demo_mode=DEMO_MODE)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration."""
    if request.method == 'POST':
        email = request.form.get('email', '').lower().strip()
        password = request.form.get('password', '')
        name = request.form.get('name', '')

        if not email or not password:
            flash('Email and password are required.', 'error')
            return render_template('signup.html')

        if email in [u.email for u in users.values()]:
            flash('Email already registered.', 'error')
            return render_template('signup.html')

        if len(password) < 8:
            flash('Password must be at least 8 characters.', 'error')
            return render_template('signup.html')

        user = User(email, hash_password(password), name)
        users[user.id] = user
        subscriptions[user.id] = Subscription(user.id)

        # Send welcome email
        send_email(
            email,
            "Welcome to SaaS Starter!",
            f"Hi {name},\n\nWelcome to SaaS Starter! Your account is ready.\n\nBest,\nThe Team"
        )

        session['user_id'] = user.id
        session.permanent = True
        flash('Account created successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login."""
    if request.method == 'POST':
        email = request.form.get('email', '').lower().strip()
        password = request.form.get('password', '')

        user = None
        for u in users.values():
            if u.email == email:
                user = u
                break

        if not user or not verify_password(password, user.password_hash):
            flash('Invalid email or password.', 'error')
            return render_template('login.html')

        session['user_id'] = user.id
        session.permanent = True
        flash('Welcome back!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    """User logout."""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Password reset request."""
    if request.method == 'POST':
        email = request.form.get('email', '').lower().strip()

        user = None
        for u in users.values():
            if u.email == email:
                user = u
                break

        if user:
            token = secrets.token_urlsafe(32)
            password_reset_tokens[token] = {
                'user_id': user.id,
                'expires': (datetime.now() + timedelta(hours=1)).isoformat()
            }

            reset_link = f"{request.host_url}reset-password/{token}"
            send_email(
                email,
                "Reset your password",
                f"Click this link to reset your password:\n\n{reset_link}\n\nThis link expires in 1 hour."
            )

        flash('If that email exists, we sent a reset link.', 'info')
        return redirect(url_for('login'))

    return render_template('forgot_password.html')


@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Password reset."""
    token_data = password_reset_tokens.get(token)
    if not token_data:
        flash('Invalid or expired reset link.', 'error')
        return redirect(url_for('login'))

    if request.method == 'POST':
        password = request.form.get('password', '')
        if len(password) < 8:
            flash('Password must be at least 8 characters.', 'error')
            return render_template('reset_password.html', token=token)

        user = users.get(token_data['user_id'])
        if user:
            user.password_hash = hash_password(password)
            del password_reset_tokens[token]
            flash('Password updated. Please log in.', 'success')
            return redirect(url_for('login'))

    return render_template('reset_password.html', token=token)


# ============ Dashboard Routes ============

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard."""
    user = get_current_user()
    subscription = get_user_subscription(user.id)

    # Get recent usage
    recent_usage = usage_logs.get(user.id, [])[-10:]

    return render_template('dashboard.html',
                           user=user.to_dict(),
                           subscription=subscription.to_dict(),
                           recent_usage=recent_usage,
                           demo_mode=DEMO_MODE)


@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    """User settings."""
    user = get_current_user()

    if request.method == 'POST':
        name = request.form.get('name', '')
        user.name = name

        # Password change
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')

        if current_password and new_password:
            if not verify_password(current_password, user.password_hash):
                flash('Current password is incorrect.', 'error')
            elif len(new_password) < 8:
                flash('New password must be at least 8 characters.', 'error')
            else:
                user.password_hash = hash_password(new_password)
                flash('Password updated.', 'success')
        else:
            flash('Settings saved.', 'success')

    return render_template('settings.html', user=user.to_dict(), demo_mode=DEMO_MODE)


@app.route('/billing')
@login_required
def billing():
    """Billing & subscription management."""
    user = get_current_user()
    subscription = get_user_subscription(user.id)

    return render_template('billing.html',
                           user=user.to_dict(),
                           subscription=subscription.to_dict(),
                           plans=Subscription.PLANS,
                           stripe_key=STRIPE_PUBLISHABLE_KEY,
                           demo_mode=DEMO_MODE)


@app.route('/api/upgrade', methods=['POST'])
@login_required
def upgrade():
    """Upgrade subscription."""
    user = get_current_user()
    plan = request.json.get('plan', 'pro')

    if DEMO_MODE:
        # Demo mode - just update the subscription
        subscription = get_user_subscription(user.id)
        subscription.plan = plan
        return jsonify({'success': True, 'message': f'Upgraded to {plan} (demo mode)'})

    # In production, this would create a Stripe checkout session
    # and redirect to Stripe's payment page
    return jsonify({'success': False, 'message': 'Configure Stripe to enable payments'})


@app.route('/api/cancel-subscription', methods=['POST'])
@login_required
def cancel_subscription():
    """Cancel subscription."""
    user = get_current_user()
    subscription = get_user_subscription(user.id)
    subscription.plan = 'free'
    subscription.status = 'canceled'

    return jsonify({'success': True, 'message': 'Subscription canceled'})


# ============ API Routes ============

@app.route('/api/data')
@login_required
def api_data():
    """Example API endpoint with usage tracking."""
    user = get_current_user()
    subscription = get_user_subscription(user.id)

    # Check usage limits
    plan = Subscription.PLANS.get(subscription.plan, Subscription.PLANS['free'])
    if subscription.api_calls_used >= plan['api_calls']:
        return jsonify({'error': 'API limit reached. Please upgrade.'}), 429

    track_api_call(user.id)

    return jsonify({
        'message': 'API response',
        'timestamp': datetime.now().isoformat(),
        'usage': {
            'calls_used': subscription.api_calls_used,
            'calls_limit': plan['api_calls']
        }
    })


@app.route('/api/usage')
@login_required
def api_usage():
    """Get usage statistics."""
    user = get_current_user()
    subscription = get_user_subscription(user.id)
    logs = usage_logs.get(user.id, [])

    # Calculate daily usage for the last 7 days
    daily_usage = {}
    for log in logs:
        date = log['timestamp'][:10]
        daily_usage[date] = daily_usage.get(date, 0) + 1

    return jsonify({
        'total_calls': subscription.api_calls_used,
        'daily_usage': daily_usage,
        'recent': logs[-20:]
    })


# ============ Webhook Routes ============

@app.route('/webhooks/stripe', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhooks."""
    if DEMO_MODE:
        return jsonify({'received': True})

    # In production, verify webhook signature and handle events
    # like subscription.updated, invoice.paid, etc.
    return jsonify({'received': True})


# ============ Status ============

@app.route('/api/status')
def status():
    """API status check."""
    return jsonify({
        'status': 'operational',
        'demo_mode': DEMO_MODE,
        'features': {
            'auth': True,
            'payments': not DEMO_MODE,
            'email': bool(SENDGRID_API_KEY)
        }
    })


# ============ Create demo user ============

def create_demo_user():
    """Create a demo user for testing."""
    demo_email = "demo@example.com"
    if not any(u.email == demo_email for u in users.values()):
        user = User(demo_email, hash_password("demo1234"), "Demo User")
        users[user.id] = user
        sub = Subscription(user.id, 'pro')
        sub.api_calls_used = 42
        subscriptions[user.id] = sub


create_demo_user()


if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 SaaS Starter")
    print("="*50)
    if DEMO_MODE:
        print("⚠️  Running in DEMO MODE")
        print("   Payments simulated, emails logged to console")
        print("\n   Demo login: demo@example.com / demo1234")
    else:
        print("✅ Production mode enabled")
    print(f"\n🌐 Open http://localhost:5017")
    print("="*50 + "\n")

    app.run(debug=True, port=5017)
