# Quick Start: Deploy to Render.com

This is a condensed version of the deployment guide. For full details, see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).

---

## Files Added for Deployment

The following files have been created/modified to support Render deployment:

### New Files
- **Procfile** - Tells Render how to run your services
- **render.yaml** - Configuration for Render services (optional, can use UI instead)
- **DEPLOYMENT_GUIDE.md** - Full step-by-step deployment guide
- **RENDER_QUICK_START.md** - This file

### Modified Files
- **database.py** - Now supports both SQLite (local) and PostgreSQL (cloud)
- **telegram_bot.py** - Supports both polling (local) and webhook (cloud) modes
- **web_dashboard.py** - Production-ready configuration
- **requirements.txt** - Added gunicorn and psycopg2-binary for cloud deployment
- **.env.example** - Updated with cloud deployment variables

---

## 5-Minute Deployment Checklist

### Step 1: Push to GitHub (2 minutes)
```bash
cd "Finace Recorder Bot V1"
git init
git add .
git commit -m "Ready for Render deployment"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

### Step 2: Create Render Account (1 minute)
1. Go to https://render.com
2. Sign up with GitHub (no credit card needed)
3. Authorize Render to access your repositories

### Step 3: Create Database (1 minute)
1. Dashboard → **New +** → **PostgreSQL**
2. Name: `finance-db`, Free tier
3. Create → Copy **Internal Database URL**

### Step 4: Deploy Web Service (30 seconds)
1. **New +** → **Web Service**
2. Connect GitHub repo
3. Settings:
   - Name: `finance-dashboard`
   - Start Command: `gunicorn web_dashboard:app --bind 0.0.0.0:$PORT --workers 2`
   - Free tier
4. Environment Variables:
   - `DATABASE_URL` = (paste database URL)
   - `TELEGRAM_BOT_TOKEN` = (your bot token)
5. **Create** → Copy your web service URL

### Step 5: Deploy Bot Worker (30 seconds)
1. **New +** → **Background Worker**
2. Connect same repo
3. Settings:
   - Name: `finance-telegram-bot`
   - Start Command: `python telegram_bot.py`
   - Free tier
4. Environment Variables:
   - `DATABASE_URL` = (paste database URL)
   - `TELEGRAM_BOT_TOKEN` = (your bot token)
   - `RENDER_EXTERNAL_URL` = (your web service URL from step 4)
5. **Create**

### Step 6: Test (1 minute)
1. Open web dashboard URL
2. Message your Telegram bot: `/start`
3. Try `/add` to create a record
4. Refresh dashboard to see the record

---

## Environment Variables Reference

### Required for Both Services

| Variable | Value | Where to Get It |
|----------|-------|-----------------|
| `DATABASE_URL` | PostgreSQL connection string | Render database page → "Internal Database URL" |
| `TELEGRAM_BOT_TOKEN` | Your bot token | Telegram @BotFather |

### Required for Bot Worker Only

| Variable | Value | Where to Get It |
|----------|-------|-----------------|
| `RENDER_EXTERNAL_URL` | Your web service URL | Render web service page → URL at top |

---

## Troubleshooting

### Bot Not Responding
- Check bot worker logs in Render dashboard
- Verify `RENDER_EXTERNAL_URL` is correct
- Ensure all env variables are set

### Database Connection Error
- Verify `DATABASE_URL` is correct (use "Internal" not "External" URL)
- Check database is running (green status in Render)
- Make sure services are in same region as database

### Web Service Not Loading
- Check web service logs
- Verify build completed successfully
- Wait 3-5 minutes after first deploy

---

## Important Notes

### Free Tier Limitations
- Services **sleep after 15 minutes** of inactivity
- First request takes **30-50 seconds** to wake up
- Database **expires after 90 days** (you'll get warning at 84 days)
- **750 hours/month** per service (enough for 24/7)

### How Your App Works Now

**Local Development** (SQLite, Polling):
```bash
# No DATABASE_URL or RENDER_EXTERNAL_URL set
python web_dashboard.py    # Uses SQLite, runs on localhost:5000
python telegram_bot.py     # Uses polling mode (keeps running)
```

**Cloud Production** (PostgreSQL, Webhook):
```bash
# DATABASE_URL and RENDER_EXTERNAL_URL are set
gunicorn web_dashboard:app # Uses PostgreSQL, port from $PORT
python telegram_bot.py     # Uses webhook mode (HTTP server)
```

Your code **automatically detects** which mode to use based on environment variables.

---

## Keeping Services Awake (Optional)

To prevent 15-minute sleep:

1. Sign up at https://uptimerobot.com (free)
2. Add HTTP(s) monitor for your web dashboard URL
3. Set interval to 5 minutes
4. Done! Your dashboard stays awake 24/7

**Note**: Bot worker doesn't sleep, so it's always active.

---

## Next Steps After Deployment

### Day 1: Verify Everything Works
- Test all bot commands: `/start`, `/add`, `/summary`, `/records`, `/categories`
- Test dashboard: view charts, export Excel, add categories
- Monitor logs for any errors

### Week 1: Customize
- Add your own expense/income categories
- Start recording actual financial data
- Share dashboard URL with family/team if needed

### Month 1: Optimize
- Set up UptimeRobot to prevent sleeping
- Consider paid upgrade ($7/mo) for:
  - No sleeping
  - Permanent database
  - Daily backups

---

## Cost Breakdown

| Service | Free Tier | Your Usage | Cost |
|---------|-----------|------------|------|
| Web Service | 750 hrs/mo | ~720 hrs/mo | **$0** |
| Bot Worker | 750 hrs/mo | ~720 hrs/mo | **$0** |
| PostgreSQL | 90 days | 1 database | **$0** |
| **TOTAL** | | | **$0/month** |

### Optional Upgrades
- **No sleeping + better performance**: $7/month per service
- **Permanent PostgreSQL with backups**: $7/month
- **Total for fully upgraded**: ~$21/month

---

## Alternative Free Hosting

If Render doesn't work for you:

1. **Railway.app** - $5 credit/month, no sleep
2. **Fly.io** - 3 free VMs, more complex setup
3. **PythonAnywhere** - 1 free web app, limited features
4. **Oracle Cloud** - Most powerful free tier, complex setup

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for details on each.

---

## Support & Resources

- **Full Guide**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- **Render Docs**: https://render.com/docs
- **Telegram Bot API**: https://core.telegram.org/bots/api
- **Flask Docs**: https://flask.palletsprojects.com/

---

## Summary

You now have a **completely free** cloud-hosted finance tracker with:
- ✅ 24/7 Telegram bot
- ✅ Web dashboard with charts
- ✅ PostgreSQL database
- ✅ Auto-deployment from GitHub
- ✅ No credit card required

**Happy tracking!** 💰
