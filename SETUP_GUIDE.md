# 🚀 Inditex Ops Reporter — Setup Guide
## For Complete Beginners · Step-by-Step

---

## What You Need Before Starting
- A laptop with internet access
- Python installed (if not, see Step 0)
- ~10 minutes

---

## STEP 0 — Check Python is installed

Open VS Code → open a Terminal (menu: Terminal → New Terminal) → type:

```
python --version
```

You should see something like `Python 3.11.x`. If you get an error, download Python from python.org/downloads (choose the latest version, tick "Add to PATH" during install).

---

## STEP 1 — Create a folder for the project

In your Terminal, type these commands one by one (press Enter after each):

```
cd Desktop
mkdir inditex-ops-reporter
cd inditex-ops-reporter
```

---

## STEP 2 — Copy the app files

Copy `app.py` and `requirements.txt` (from this folder) into your `inditex-ops-reporter` folder.

---

## STEP 3 — Install the required packages

In your Terminal (make sure you're inside the `inditex-ops-reporter` folder), run:

```
pip install -r requirements.txt
```

Wait for it to finish. You'll see packages downloading — this is normal.

---

## STEP 4 — Get your Anthropic API Key

1. Go to: https://console.anthropic.com
2. Sign up or log in
3. Click "API Keys" in the left menu
4. Click "Create Key" → give it a name → Copy the key (starts with `sk-ant-`)
5. Keep it somewhere safe (like a Notepad file) — you'll paste it into the app

---

## STEP 5 — Run the app

In your Terminal, type:

```
streamlit run app.py
```

Your browser will automatically open with the app running at:
`http://localhost:8501`

---

## STEP 6 — Use the app

1. Paste your API key into the sidebar (left side)
2. Select your brand and focus area
3. Go to the "Sample Data" tab and download the sample CSV
4. Come back to "Upload & Generate", upload the CSV
5. Click ⚡ Generate AI Report
6. Watch the magic happen!

---

## STEP 7 (Optional) — Run it automatically on startup using NSSM

If you want the app to always be running in the background on your Windows laptop:

1. Download NSSM from nssm.cc/download
2. Open a Terminal as Administrator and navigate to the NSSM folder
3. Run:
   ```
   nssm install InditexOpsReporter
   ```
4. In the window that appears:
   - **Path**: browse to your Python location (run `where python` to find it)
   - **Arguments**: `-m streamlit run C:\Users\YourName\Desktop\inditex-ops-reporter\app.py`
   - Click Install Service
5. Now the app runs automatically every time your laptop starts

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `streamlit: command not found` | Run `pip install streamlit` again |
| App opens but API call fails | Double-check your API key has no extra spaces |
| Excel file not loading | Make sure you saved it as .xlsx not .xls |
| Port already in use | Run `streamlit run app.py --server.port 8502` |

---

## For the Workshop Demo

**Best flow for a 5-minute demo:**
1. Open the app in your browser (have it running before the session)
2. Show the Sample Data tab — explain what columns represent
3. Switch to Upload & Generate — upload the sample CSV
4. Fill in: Brand = Zara, Focus = Overall Ecommerce Operations
5. In "Additional Context" type: "Flash sale ran yesterday, 30% off all outerwear"
6. Click Generate and let the AI do the work live
7. Scroll through the report with the heads — point out the Anomalies and Recommended Actions sections

**Talking point for leadership:**
> "This used to take 45–90 minutes every morning. This does it in 8 seconds, and it's smarter — it catches things we'd miss."

---

Questions? Ask Claude at claude.ai 😊
