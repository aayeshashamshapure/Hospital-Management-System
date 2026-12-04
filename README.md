# Hospital Management System

A beginner-friendly Flask + SQLAlchemy + Bootstrap project for managing patients,
doctors, appointments and income/expense transactions.

## Features

- Dashboard with patient, doctor and appointment totals
- Patient add, list, search, edit and delete
- Doctor add, list, search and delete
- Appointment scheduling, status updates, search and delete
- Income and expense records with category charts
- Responsive Bootstrap interface

## Run locally (Windows)

1. Extract this ZIP and open the `Hospital_Management_System` folder in VS Code.
2. Open Terminal in that folder and run:

```bash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

3. Open http://127.0.0.1:5000.

For local use, the app creates `instance/hospital.db` automatically. You do not need
to create a database manually.

## Deploy on Vercel

This project is configured for Vercel's native Python/Flask runtime. **Use a hosted
PostgreSQL database for deployment. Do not rely on SQLite on Vercel**: serverless
function storage is temporary and your data can disappear between deployments or
function instances.

### 1. Create a free PostgreSQL database

1. Create an account at https://neon.tech.
2. Create a project and database.
3. In the Neon dashboard, open **Connect** and copy the pooled connection string.
4. Keep it private. Do not paste it into source code or commit it to GitHub.

### 2. Upload this project to GitHub

1. Sign in at https://github.com and create a new repository.
2. Extract this ZIP.
3. Open the extracted `Hospital_Management_System` folder.
4. Upload its contents to the repository (the files `app.py`, `requirements.txt`,
   `vercel.json`, `templates/` and `static/` should be at the repository root).
5. Commit the files.

You can also use Git from the project folder:

```bash
git init
git add .
git commit -m "Prepare Hospital Management System for deployment"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/Hospital-Management-System.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

### 3. Deploy with Vercel

1. Sign in at https://vercel.com using your GitHub account.
2. Choose **Add New → Project**.
3. Import the GitHub repository you just created.
4. Vercel should detect the Python/Flask app automatically.
5. In **Environment Variables**, add:
   - `DATABASE_URL` = the Neon pooled PostgreSQL connection string
   - `SECRET_KEY` = a long random secret (generate one; do not use the example value)
6. Add these variables to **Production** (and Preview too if you want preview deployments to work).
7. Click **Deploy**.
8. When deployment finishes, open the Vercel domain shown on the project overview.

If Vercel asks for a framework preset, select **Other**. Leave the build command and output directory blank unless Vercel specifically asks otherwise. The Flask app is exported as `app` from the root `app.py`.

### 4. Check that it works

- Open the deployed URL.
- Add a test doctor and patient.
- Schedule a test appointment.
- Add a sample income/expense transaction.
- Refresh the page and confirm the records remain. If they remain after refresh, the app is talking to the hosted database.

### 5. Updating the site

After connecting GitHub to Vercel, push new commits to the connected branch. Vercel automatically creates a new deployment.

## Do I have to pay?

For a small personal/college demonstration, you can usually start at **₹0**:

- Vercel Hobby is free for personal, non-commercial projects, within its usage limits.
- Neon has a free PostgreSQL tier with usage and storage limits.
- You do not need to buy a custom domain; Vercel gives you a `vercel.app` address.

Free-plan terms and quotas can change. Vercel Hobby is intended for personal, non-commercial use. A commercial/production hospital system may require paid services and professional security/compliance work.

## Important safety note

This is an educational demo, **not a production-ready hospital information system**.
It currently has no user login/roles, and it is not designed to protect real patient
records. Do not enter real patient names, phone numbers, addresses, diagnoses or
other personal/medical information. Before any real-world use, add authentication,
role-based permissions, CSRF protection, audit logging, backups, encryption and
a privacy/security review. Confirm applicable healthcare and data-protection rules.
