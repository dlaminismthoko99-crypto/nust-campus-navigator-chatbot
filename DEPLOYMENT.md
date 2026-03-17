# Deployment via GitHub + Railway

## 1) Push code to GitHub

```bash
git init
git add .
git commit -m "Initial CampusNavigator chatbot"
git branch -M main
git remote add origin <your-git-repo-url>
git push -u origin main
```

## 2) Set Railway secrets

In GitHub repo settings -> Secrets and variables -> Actions:
- `RAILWAY_API_KEY` = your Railway API key
- `RAILWAY_PROJECT_ID` = your Railway project ID (from Railway project settings)

## 3) Connect Railway project

1. Open Railway dashboard.
2. Create new project and connect to GitHub repo or use existing project.
3. Make sure `Procfile` exists (`web: python app.py`).
4. Set environment variable `PORT` if needed (Railway sets automatically).

## 4) Deploy automatically

Push to `main` branch. GitHub Actions workflow `.github/workflows/deploy.yml` will run and deploy to Railway.

## 5) Get public URL

After deployment, Railway returns a public app URL like `https://<project>.railway.app`.

## Troubleshooting

- If workflow fails with `railwayToken` not found, verify secret `RAILWAY_API_KEY` exists.
- If `railwayAction` fails, check `railwayProjectId`.
- If app doesn't start, ensure `app.py` uses environment `PORT` and has `Procfile`.
