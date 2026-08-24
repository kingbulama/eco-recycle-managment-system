# Deploy Eco Recycle to Render

## What is included

- `render.yaml` creates one Python web service and one PostgreSQL database.
- Gunicorn serves the Flask app through `backend.wsgi:app`.
- Render's `DATABASE_URL` is used for persistent users, passwords, pickups, complaints, rewards, and payouts.
- Passwords are hashed with bcrypt before storage.

## Step 1: Put the project in GitHub

1. Create a new repository on GitHub, for example `eco-recycle-management`.
2. Open PowerShell in `C:\eco_recycle_management_system`.
3. Run:

```powershell
git init
git add .
git commit -m "Prepare Eco Recycle for Render"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/eco-recycle-management.git
git push -u origin main
```

Do not commit `.env`, `eco_recycle.db`, `.venv`, or passwords. They are excluded by `.gitignore`.

## Step 2: Create the Render service

1. Sign in at https://render.com.
2. Select **New** then **Blueprint**.
3. Connect the GitHub repository.
4. Render detects `render.yaml`.
5. Select the branch `main`.
6. Confirm the web service and PostgreSQL database.
7. Click **Apply**.

Render uses:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --bind 0.0.0.0:$PORT backend.wsgi:app`
- Health check: `/api/health`

## Step 3: Set the admin credentials

In the Render dashboard, open the web service and select **Environment**. Set:

```text
DEMO_MODE=true
DEMO_ADMIN_EMAIL=admin@ecorecycle.local
DEMO_ADMIN_PASSWORD=ECO-ZAHRADDENSULEIMAN-2026
```

The admin login on the main page uses the same values. Keep `DEMO_ADMIN_PASSWORD` private. Render will restart the service after saving.

## Step 4: Add payment configuration

For real cash payments, add the Paystack secret in Render Environment:

```text
PAYSTACK_SECRET_KEY=your-paystack-secret-key
```

Never place this value in GitHub or frontend JavaScript. The current app records and approves payouts; a production payment integration should call Paystack after admin approval.

## Step 5: Open and test the deployed app

After deployment, open the Render URL, for example:

```text
https://eco-recycle-management.onrender.com
```

Check:

```text
https://YOUR-RENDER-URL.onrender.com/api/health
```

Expected response:

```json
{"status":"ok"}
```

Then verify:

1. Register a resident account.
2. Sign in as the resident.
3. Submit a pickup.
4. Open the Admin access tab.
5. Sign in with the certified admin credentials.
6. Review the pickup and any reward request.
7. Open Customer care and submit a complaint.

## Important production notes

- Render PostgreSQL is the persistent store. Do not rely on SQLite in production.
- Set `DEMO_MODE=false` after creating a real admin-management process. The current demo admin seed is intended for development and initial hosting setup.
- Use HTTPS, which Render provides for the service URL.
- Rotate the JWT and admin secrets if they are exposed.
- Account numbers should be encrypted or tokenized before a public financial launch.
- Configure a custom domain and email notifications before production use.
