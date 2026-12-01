# Setup guide

Legend used below: 🔴 manual action (you, in a browser or app) · 🟢 terminal command · 🔵 Claude Code prompt

---

## Volume 1 — Create the repo

🔴 Create a new empty repo on GitHub (no README, no .gitignore). Suggested name: `food-system-map`.

🟢 In the folder with these files:
```bash
git init
git add .
git commit -m "Initial commit: semicircle systems map"
git branch -M main
git remote add origin https://github.com/<your-username>/food-system-map.git
git push -u origin main
```

---

## Volume 2 — Check it runs locally

🟢
```bash
python3 -m http.server 8000
```

🔴 Open http://localhost:8000 and confirm you see 13 pills, 9 circles and the grey curves.

🟢 Optional automatic check:
```bash
pip install playwright && playwright install chromium
python3 tools/verify.py
```
Expect four PASS lines.

---

## Volume 3 — Deploy (optional)

🔴 In Vercel: Add New → Project → import the GitHub repo. Framework preset: **Other**. No build command,
no output directory. Deploy.

🔴 Every push to `main` now redeploys automatically.

---

## Volume 4 — Start with a coding agent

🟢 From the repo folder:
```bash
claude
```

🔵 First prompt (orientation, no edits):
```
Read CLAUDE.md, README.md, data.js and map.js. Summarise how the layout works in your own words,
list the rules I must not break, then run tools/verify.py and report the result. Make no changes yet.
```

🔵 Add the real font:
```
I have Proxima Nova Semibold as a .woff2 in fonts/. Add the @font-face in styles.css, keep Montserrat as the
fallback, and run tools/verify.py to confirm the layout still passes.
```

🔵 Make the curves flow more (explore):
```
Try a longer, more sweeping curve style like a flow/chord diagram, where lines leave the pill and arrive at the
circle with longer handles. Make the handle factor in map.js easy to tweak, show me 3 values side by side as
screenshots, and keep tools/verify.py passing.
```

🔵 Mobile layout:
```
The map is ~1900px wide and unreadable on phones. Propose two mobile approaches (for example a pan/zoom
version and a stacked list that reveals connections on tap). Do not implement yet; wait for my pick.
```

🔵 Port to a Framer code component:
```
Port map.js and styles.css into a single Framer code component (React, TypeScript) with props for the colours,
curve strength and font. Keep the same layout algorithm. Explain anything that cannot be done inside Framer.
```
