# Domain SEO Analyzer: Chrome Extension + Flask API

A Manifest V3 **Chrome extension** that collects domains from GoDaddy Auctions pages and sends them to a small **Python / Flask API**. The API looks up each domain's Wayback Machine history and uses the **OpenAI API** to produce a quick SEO and brandability assessment.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000?logo=flask&logoColor=white)
![Chrome Extension](https://img.shields.io/badge/Chrome-Manifest_V3-4285F4?logo=googlechrome&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?logo=openai&logoColor=white)

## How it works

```mermaid
flowchart LR
  P[GoDaddy Auctions page] --> X[Extension: popup.js + background.js]
  X -->|domains| F[Flask server.py]
  F --> W[Wayback Machine API]
  F --> O[OpenAI API]
  F -->|analysis JSON| X
```

## Run it

```bash
pip install flask flask-cors requests openai
export OPENAI_API_KEY=sk-...       # then read it in server.py instead of the placeholder
python server.py
```

Then load the folder as an unpacked extension in `chrome://extensions` (Developer mode → Load unpacked).

Related: [godaddy-domain-scraper-extension](https://github.com/ambuj90/godaddy-domain-scraper-extension) · [godaddy-auctions dashboard](https://github.com/ambuj90/godaddy-auctions)

---

Built by [Ambuj Sharma](https://ambujsharma.com)
