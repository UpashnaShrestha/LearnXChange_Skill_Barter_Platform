# 📧 Email Setup Guide - Enable Real Email Sending

## Current Status
- ✅ Email verification code is implemented
- ❌ Emails only print to console (development mode)
- ❌ Users don't receive emails in their inbox

---

## 🚀 How to Enable Real Email Sending

### Option 1: Gmail (Easiest for Testing)

#### Step 1: Get Gmail App Password
1. Go to your Google Account: https://myaccount.google.com/
2. Enable **2-Factor Authentication** (required)
3. Go to **App Passwords**: https://myaccount.google.com/apppasswords
4. Select "Mail" and "Windows Computer"
5. Click "Generate"
6. Copy the 16-character password

#### Step 2: Create `.env` File
Create a file named `.env` in your project root:

```env
# Enable real email sending
USE_REAL_EMAIL=True

# Gmail SMTP Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-16-char-app-password
DEFAULT_FROM_EMAIL=noreply@skillbarter.com
```

#### Step 3: Install python-decouple
```bash
pip install python-decouple
```

#### Step 4: Update settings.py
Add at the top of `settings.py`:
```python
from decouple import config
```

Then the email configuration will automatically read from `.env` file.

#### Step 5: Test It
```bash
python manage.py runserver
```

Register a new user - they will receive a real email!

---

### Option 2: SendGrid (Best for Production)

#### Why SendGrid?
- ✅ 100 emails/day FREE forever
- ✅ Better deliverability than Gmail
- ✅ Professional email service
- ✅ Email analytics

#### Setup Steps:
1. Sign up at https://sendgrid.com/
2. Create API Key
3. Update `.env`:

```env
USE_REAL_EMAIL=True
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your-sendgrid-api-key
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

---

### Option 3: Keep Console Mode (Development Only)

If you want to keep testing mode:

```env
USE_REAL_EMAIL=False
```

Emails will print to terminal/console only.

---

## 🧪 Testing Email Verification

### Test Registration Flow:
1. Start server: `python manage.py runserver`
2. Go to: http://127.0.0.1:8000/register/
3. Register with your real email
4. Check your inbox for verification email
5. Click the verification link
6. Email verified! ✅

### If Using Console Mode:
1. Check terminal output
2. Copy verification URL
3. Paste in browser
4. Email verified! ✅

---

## 📋 What Emails Are Sent?

### 1. Registration Verification Email
- **When:** User registers
- **To:** User's email
- **Contains:** Verification link (24-hour expiry)
- **Template:** `templates/emails/verification_email.html`

### 2. Welcome Email
- **When:** User verifies email
- **To:** User's email
- **Contains:** Welcome message, getting started guide
- **Template:** `templates/emails/welcome_email.html`

---

## ⚠️ Important Notes

### Gmail Limitations:
- Max 500 emails/day
- May be marked as spam
- Requires App Password (not regular password)

### Security:
- ✅ Never commit `.env` file to git
- ✅ `.env` is already in `.gitignore`
- ✅ Use environment variables in production

### Troubleshooting:
- **"Authentication failed"**: Check App Password
- **"Connection refused"**: Check firewall/port 587
- **Emails in spam**: Use SendGrid or verify domain

---

## 🎯 Quick Start Commands

```bash
# 1. Install dependencies
pip install python-decouple

# 2. Create .env file
echo "USE_REAL_EMAIL=True" > .env
echo "EMAIL_HOST_USER=your-email@gmail.com" >> .env
echo "EMAIL_HOST_PASSWORD=your-app-password" >> .env

# 3. Run server
python manage.py runserver

# 4. Test registration
# Visit http://127.0.0.1:8000/register/
```

---

## ✅ Verification Checklist

- [ ] Created `.env` file
- [ ] Added Gmail App Password or SendGrid API key
- [ ] Set `USE_REAL_EMAIL=True`
- [ ] Installed python-decouple
- [ ] Tested registration
- [ ] Received email in inbox
- [ ] Clicked verification link
- [ ] Email verified successfully

---

## 📞 Support

**Email not sending?**
1. Check `.env` file exists
2. Verify credentials are correct
3. Check terminal for error messages
4. Try SendGrid instead of Gmail

**Still not working?**
- Check spam folder
- Verify 2FA is enabled (Gmail)
- Use correct App Password (not regular password)
- Check firewall settings

---

**Your email verification system is ready - just configure the SMTP settings!** 🎉
