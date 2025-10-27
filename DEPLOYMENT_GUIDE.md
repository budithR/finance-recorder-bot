# Deployment Guide: Finance Recorder Bot on Render.com

This guide will help you deploy your Finance Recorder Bot (Telegram Bot + Web Dashboard) to Render.com for **FREE**.

---

## Prerequisites

Before starting, make sure you have:

1. A **GitHub account** (free)
2. A **Render.com account** (free - no credit card required)
3. Your **Telegram Bot Token** (from @BotFather)
4. **Git installed** on your computer

---

## Step 1: Prepare Your GitHub Repository

### 1.1 Initialize Git Repository (if not already done)

```bash
cd "Finace Recorder Bot V1"
git init
```

### 1.2 Create .gitignore (Important!)

The `.gitignore` file is already configured. Make sure it includes:
```
.env
finance_records.db
__pycache__/
*.pyc
```

### 1.3 Commit Your Code

```bash
git add .
git commit -m "Initial commit: Finance Recorder Bot for Render deployment"
```

### 1.4 Push to GitHub

1. Go to [GitHub](https://github.com) and create a new repository named `finance-recorder-bot`
2. **DO NOT** initialize it with README, .gitignore, or license
3. Copy the remote URL (e.g., `https://github.com/yourusername/finance-recorder-bot.git`)
4. Run these commands:

```bash
git remote add origin https://github.com/yourusername/finance-recorder-bot.git
git branch -M main
git push -u origin main
```

---

## Step 2: Set Up Render.com

### 2.1 Sign Up for Render

1. Go to [Render.com](https://render.com)
2. Click "Get Started"
3. Sign up with your **GitHub account** (easiest method)
4. Authorize Render to access your GitHub repositories

### 2.2 Create PostgreSQL Database

1. Click **"New +"** button in the Render dashboard
2. Select **"PostgreSQL"**
3. Fill in the details:
   - **Name**: `finance-db`
   - **Database**: `finance_records`
   - **User**: `finance_user`
   - **Region**: Choose closest to you (e.g., Oregon)
   - **PostgreSQL Version**: 16 (latest)
   - **Instance Type**: **Free** (select this!)
4. Click **"Create Database"**
5. **Wait 2-3 minutes** for the database to provision
6. Once ready, go to the database page and find:
   - **Internal Database URL** (copy this for later)

---

## Step 3: Deploy Web Dashboard

### 3.1 Create Web Service

1. Click **"New +"** → **"Web Service"**
2. Connect to your GitHub repository: `finance-recorder-bot`
3. Fill in the details:
   - **Name**: `finance-dashboard`
   - **Region**: Same as database (e.g., Oregon)
   - **Branch**: `main`
   - **Root Directory**: Leave blank (or enter `Finace Recorder Bot V1` if repo has multiple folders)
   - **Runtime**: **Python 3**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn web_dashboard:app --bind 0.0.0.0:$PORT --workers 2`
   - **Instance Type**: **Free**

### 3.2 Add Environment Variables

Scroll down to **"Environment Variables"** and add:

| Key | Value | Notes |
|-----|-------|-------|
| `DATABASE_URL` | *Paste Internal Database URL* | From Step 2.2 |
| `TELEGRAM_BOT_TOKEN` | *Your bot token* | From @BotFather |
| `PYTHON_VERSION` | `3.11.0` | Optional, ensures correct Python |

### 3.3 Deploy

1. Click **"Create Web Service"**
2. **Wait 3-5 minutes** for deployment
3. Watch the logs for any errors
4. Once deployed, you'll see your dashboard URL (e.g., `https://finance-dashboard.onrender.com`)

---

## Step 4: Deploy Telegram Bot Worker

### 4.1 Create Background Worker

1. Click **"New +"** → **"Background Worker"**
2. Connect to the same GitHub repository
3. Fill in the details:
   - **Name**: `finance-telegram-bot`
   - **Region**: Same as database and web service
   - **Branch**: `main`
   - **Root Directory**: Leave blank
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python telegram_bot.py`
   - **Instance Type**: **Free**

### 4.2 Add Environment Variables

Add these environment variables:

| Key | Value |
|-----|-------|
| `DATABASE_URL` | *Paste Internal Database URL* |
| `TELEGRAM_BOT_TOKEN` | *Your bot token* |
| `RENDER_EXTERNAL_URL` | `https://finance-dashboard.onrender.com` |
| `PYTHON_VERSION` | `3.11.0` |

**Important**: The `RENDER_EXTERNAL_URL` should be your **web dashboard URL** from Step 3.3.

### 4.3 Deploy

1. Click **"Create Background Worker"**
2. **Wait 2-3 minutes** for deployment
3. Check logs to ensure bot is running: "Bot is running in webhook mode..."

---

## Step 5: Verify Deployment

### 5.1 Test Web Dashboard

1. Open your dashboard URL: `https://finance-dashboard.onrender.com`
2. You should see the Finance Recorder Dashboard
3. Try generating demo data to test functionality

### 5.2 Test Telegram Bot

1. Open Telegram and go to your bot
2. Send `/start` command
3. You should receive the welcome message
4. Try adding a record with `/add`
5. Check the dashboard to see if the record appears

### 5.3 Common Issues

**Problem**: Bot not responding
- **Solution**: Check the worker logs in Render dashboard
- Verify `RENDER_EXTERNAL_URL` matches your web service URL
- Ensure bot token is correct

**Problem**: Database connection errors
- **Solution**: Check `DATABASE_URL` is correctly set
- Verify database is running (check database page)
- Make sure all services are in the same region

**Problem**: Web service shows errors
- **Solution**: Check build logs
- Verify all files (database.py, web_dashboard.py) are in repository
- Check requirements.txt includes all dependencies

---

## Step 6: Monitor Your Application

### 6.1 Free Tier Limitations

Render free tier includes:
- **750 hours/month** (enough for 24/7 uptime of ONE service)
- **Services sleep after 15 minutes** of inactivity
- **First request takes 30-50 seconds** to wake up
- **PostgreSQL: 90 days expiration** (warning at 84 days)

### 6.2 Keep Services Awake (Optional)

To prevent the web dashboard from sleeping, use a free uptime monitor:

**UptimeRobot** (recommended):
1. Sign up at [UptimeRobot.com](https://uptimerobot.com)
2. Add new monitor:
   - **Type**: HTTP(s)
   - **URL**: Your dashboard URL
   - **Monitoring Interval**: 5 minutes
3. This will ping your dashboard every 5 minutes, keeping it awake

**Note**: The background worker (Telegram bot) doesn't sleep, so it's always active.

---

## Step 7: Update Your Application

### 7.1 Local Changes

When you make changes locally:

```bash
git add .
git commit -m "Description of changes"
git push origin main
```

### 7.2 Render Auto-Deploy

Render automatically detects changes and redeploys:
1. Go to Render dashboard
2. Navigate to your service
3. You'll see "Deploy in progress..."
4. Wait 2-3 minutes for deployment

### 7.3 Manual Deploy

If auto-deploy doesn't work:
1. Go to service page in Render
2. Click **"Manual Deploy"** → **"Deploy latest commit"**

---

## Step 8: View Logs

### How to Check Logs

For each service (web dashboard, bot worker, database):
1. Click on the service name in Render dashboard
2. Go to **"Logs"** tab
3. View real-time logs

### Useful Log Commands

In the logs, you'll see:
- **Web Dashboard**: Request logs, errors
- **Bot Worker**: Bot messages, user interactions
- **Database**: Connection logs, queries (limited in free tier)

---

## Security Best Practices

### Important Security Notes

1. **Never commit `.env` file** to GitHub (already in .gitignore)
2. **Use environment variables** for all secrets (already configured)
3. **Regenerate bot token** if accidentally exposed:
   - Message @BotFather in Telegram
   - Send `/token`
   - Select your bot
   - Choose "Revoke current token"
   - Update token in Render environment variables

### Database Security

- PostgreSQL on Render is **encrypted at rest**
- Connections use **SSL/TLS** encryption
- Database is **not publicly accessible** (only internal network)

---

## Costs and Billing

### Render Free Tier (Current Usage)

| Resource | Free Allowance | Your Usage |
|----------|----------------|------------|
| Web Services | 750 hours/month | ~720 hours (1 service, 24/7) |
| Background Workers | 750 hours/month | ~720 hours (1 service, 24/7) |
| PostgreSQL | 90 days, then expires | 1 database |
| Bandwidth | 100 GB/month | Minimal (~1-5 GB) |

**Total Cost**: **$0.00/month** (as long as you stay within limits)

### Paid Upgrades (Optional)

If you need more features:
- **Starter Plan ($7/month)**: No sleeping, faster instances
- **PostgreSQL ($7/month)**: Permanent database, daily backups

---

## Troubleshooting

### Database Expires After 90 Days

Render free PostgreSQL expires after 90 days. To preserve your data:

**Option 1: Export and Recreate (Free)**
1. Before expiration, export data via dashboard:
   - Use `/api/export/excel` endpoint
   - Download all records
2. After expiration, create new database
3. Import data back (manual process)

**Option 2: Upgrade to Paid ($7/month)**
- Permanent database
- Automatic daily backups
- More storage (10 GB vs 1 GB)

### Webhook Issues

If bot doesn't respond:
1. Check `RENDER_EXTERNAL_URL` is correct
2. Verify webhook is set:
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getWebhookInfo
   ```
3. Look for errors in bot worker logs
4. If needed, delete webhook and restart worker:
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/deleteWebhook
   ```

### Service Crashes

If a service keeps crashing:
1. Check logs for error messages
2. Verify all environment variables are set correctly
3. Test locally first:
   ```bash
   # Set environment variables
   export DATABASE_URL="your_postgres_url"
   export TELEGRAM_BOT_TOKEN="your_token"

   # Test web dashboard
   python web_dashboard.py

   # Test bot (in separate terminal)
   python telegram_bot.py
   ```
4. Fix errors, commit, and push to GitHub

---

## Local Development Workflow

### Running Locally with SQLite

Your code automatically detects local vs. production:

```bash
# Uses SQLite (finance_records.db)
python web_dashboard.py
python telegram_bot.py
```

### Running Locally with PostgreSQL (Testing)

To test with PostgreSQL locally:

```bash
# Set DATABASE_URL environment variable
export DATABASE_URL="your_render_postgres_url"

# Now run as normal
python web_dashboard.py
python telegram_bot.py
```

---

## Alternative Hosting Options

If Render doesn't meet your needs:

### Railway.app
- **Free Tier**: $5 credit/month
- **Pros**: No sleep, better performance
- **Cons**: Credit card required (not charged)

### Fly.io
- **Free Tier**: 3 VMs, 3 GB storage
- **Pros**: Always on, global deployment
- **Cons**: More complex setup (Dockerfile)

### PythonAnywhere
- **Free Tier**: 1 web app
- **Pros**: Very easy setup
- **Cons**: Limited CPU, older Python versions

---

## Next Steps

### Recommended Enhancements

1. **Add user authentication** for web dashboard
2. **Set up daily backups** (export to Google Drive/Dropbox)
3. **Add expense categories** specific to your needs
4. **Customize dashboard** colors and charts
5. **Add notifications** (budget alerts, weekly summaries)

---

## Support

### Need Help?

- **Render Documentation**: https://render.com/docs
- **Telegram Bot API**: https://core.telegram.org/bots/api
- **Flask Documentation**: https://flask.palletsprojects.com/
- **PostgreSQL Guide**: https://www.postgresql.org/docs/

---

## Summary

You now have a **FREE**, **cloud-hosted** finance tracking system with:
- ✅ Telegram bot for easy data entry
- ✅ Web dashboard for visualization
- ✅ PostgreSQL database (cloud-stored)
- ✅ 24/7 uptime (with UptimeRobot)
- ✅ Automatic deployments from GitHub
- ✅ No credit card required

**Your Services:**
- Web Dashboard: `https://finance-dashboard.onrender.com`
- Telegram Bot: `@YourBotName` (always available)
- Database: Managed by Render (internal access only)

**Enjoy tracking your finances!** 💰📊
