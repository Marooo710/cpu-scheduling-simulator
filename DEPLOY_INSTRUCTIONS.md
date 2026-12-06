# Publish CPU Scheduling Simulator Online (Streamlit Community Cloud)

This is the **original Python / Streamlit app** prepared for a public URL. The files are placed at the repository root for straightforward deployment.

## 1. Create your GitHub repository

1. Sign in to https://github.com/new and create a repository named `cpu-scheduling-simulator`.
2. In the repository choose **Add file > Upload files**.
3. Upload ALL the files and the `tests` and `.streamlit` directories from this extracted folder. Do **not** upload the ZIP itself: Streamlit needs individual source files available in the repository.
4. Commit the changes to the `main` branch.

## 2. Deploy

1. Open https://share.streamlit.io/ and sign in/connect GitHub.
2. Choose **Create app** > **Deploy a public app from GitHub** (labels may vary).
3. Select your repository `cpu-scheduling-simulator`, branch `main`, main file `app.py`.
4. Choose Python 3.12 in advanced options if prompted (or use provider default if compatible).
5. Click **Deploy**. Open the URL that Streamlit Cloud actually assigns; don't assume a URL in advance.

## 3. Validate the live app

- Open **Process Setup**, edit a row, and check the change persists.
- Switch the sidebar algorithm between FCFS and SRTF, then check **Simulation**.
- Inspect Gantt Chart, per-process metrics, and CSV download.
- Open **Algorithm Comparison** and change its metric.
- Check **Learn & Guide** tab.

## Local testing

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

## Troubleshooting

- In case of a package error, inspect the Cloud app's logs and confirm `requirements.txt` is committed at the repository root.
- In case of import error, confirm `scheduler.py` sits in the same directory as `app.py`.
- Public repository visibility: anyone may see your source code. Choose a private repo if your Cloud plan allows it.

## Notes

- This simulator uses only Python, Streamlit, Pandas, and Plotly; no API keys or database are required.
- The app is a CPU scheduling **simulation**, not an operating system scheduler.
- A deployment is complete **only after** Streamlit Cloud displays a working URL and you verify the live functionality.
