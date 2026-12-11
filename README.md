# CS Fundamentals

Hand-drawn study playbooks for core computer science subjects. Every concept is explained in plain words, sketched as a diagram, and backed by code whose output was actually run.

| Subject | Status | Page |
|---|---|---|
| Data Science & Visualization (BCSE1563) | Live | [`/data-science-visualization/`](data-science-visualization/) |
| Data Structures & Algorithms | Planned | |
| Operating Systems | Planned | |
| Database Management Systems | Planned | |
| Computer Networks | Planned | |
| Object-Oriented Programming | Planned | |
| Theory of Computation | Planned | |
| Computer Organization & Architecture | Planned | |

## Structure

```
index.html                          home page (generated)
assets/styles.css                   home page styles (light + dark)
data-science-visualization/         the DSV playbook, standalone page + chart images
src/home.html                       home page template
tools/build.py                      renders index.html, copies a playbook in
tools/art.py, tools/sketch.py       hand-drawn SVG illustrations
vercel.json                         static hosting config (no build step)
```

## Rebuild

The site is plain static files, so Vercel serves the repo as-is. To regenerate the home page or refresh the playbook after re-running it:

```bash
python3 tools/build.py --playbook ../dsv-playbook/site --github https://github.com/<you>/CSFundamentals
```

Preview locally with `python3 -m http.server 8000` and open http://localhost:8000.

## Data

Supermart Grocery Sales – Retail Analytics Dataset (Kaggle, CC0) and the Campus Café data from the BCSE Matplotlib practical.
