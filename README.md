# 🚀 Company Intelligence Dashboard

## AI-Powered Business Insights & Company Enrichment System

[![Live Demo](https://img.shields.io/badge/Live_Demo-Click_Here-brightgreen)](https://company-intelligence--yashdeshkar2.replit.app/)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3.2-red.svg)](https://flask.palletsprojects.com/)
[![Groq](https://img.shields.io/badge/AI-Groq_API-purple.svg)](https://groq.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents
- [Overview](#-overview)
- [Live Demo](#-live-demo)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Google Colab](#-google-colab)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [Environment Variables](#-environment-variables)
- [Contributing](#-contributing)
- [License](#-license)
- [Contact](#-contact)

---

## 🎯 Overview

The **Company Intelligence Dashboard** is an AI-powered system that automatically scrapes company websites, extracts key business information, and generates actionable insights. Built for the AI & Automation Developer Hackathon, this system combines web scraping, natural language processing, and intelligent data extraction to create comprehensive company profiles.

It uses **Flask** for the backend, a browser-based dashboard for the UI, and the **Groq API** for the model inference layer. The app is designed to enrich a company URL with business details such as name, contact info, service focus, target customer, pain points, and a suggested outreach opener.

### Key Capabilities:
- 🔍 **Smart Web Scraping** with multiple fallback approaches
- 🤖 **AI-Powered Analysis** using Groq API
- 📊 **Real-time Dashboard** for data visualization
- 🛡️ **Anti-Hallucination** prompts for reliable data
- ⚡ **Token Optimization** for efficient AI processing
- 📱 **Responsive Design** for all devices

---

## 🌐 Live Demo

### 🔗 [https://company-intelligence--yashdeshkar2.replit.app/](https://company-intelligence--yashdeshkar2.replit.app/)

**Try it yourself:**
1. Visit the live demo
2. Click "Load Sample" to see pre-enriched companies
3. Enter any company URL and click "Enrich Company"
4. View detailed business insights instantly

---

## ✨ Features

### 🔍 Smart Scraping Engine
- **Multi-Approach System**: 3 fallback scraping methods
  - BeautifulSoup with HTML parsing
  - Trafilatura for content extraction
  - HTML2Text conversion
- **Intelligent Page Selection**: Sitemap parsing & fuzzy matching
- **Boilerplate Removal**: Automatic cleanup of nav, footer, cookies
- **Rate Limiting**: Respectful crawling with delays

### 🤖 AI Analysis (Groq API)
- **Groq API Integration**: Fast business analysis with hosted models
- **Anti-Hallucination Prompts**: Prevents fabricated data
- **Token Optimization**: Reduces API costs by trimming input text
- **Smart Chunking**: Processes large websites efficiently
- **Fallback Output**: Returns structured data even when AI parsing fails

### 📊 Dashboard Features
- **Real-time Enrichment**: Process any company URL
- **Results Dashboard**: View all enriched companies
- **Sample Data**: Pre-loaded with example companies
- **Loading States**: Visual feedback during processing
- **Error Handling**: Graceful error messages
- **Stats Overview**: Summary of enriched data

### 📱 UI/UX
- **Responsive Design**: Works on desktop & mobile
- **Modern Interface**: Clean, intuitive layout
- **Real-time Updates**: Live data refresh
- **Data Cards**: Visual company profiles
- **Email Lists**: Proper array handling

---

## 🏗️ Architecture

The system follows a simple request/response flow:

1. The user submits a company URL from the web UI.
2. The Flask backend receives the request at `/enrich`.
3. The app scrapes the target website using multiple extraction methods.
4. It extracts emails, phone numbers, addresses, and page content.
5. The cleaned text is sent to the Groq-powered model for structured enrichment.
6. The result is normalized, stored in memory, and returned to the UI.

```mermaid
flowchart LR
    A[User Enter URL] --> B[Flask /enrich]
    B --> C[Scrape Website]
    C --> D[Clean & Extract Text]
    D --> E[Groq API Analysis]
    E --> F[Normalize & Validate]
    F --> G[Dashboard Results]
```

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask, Flask-CORS
- **Scraping:** requests, BeautifulSoup4, trafilatura, html2text
- **AI:** Groq API
- **Frontend:** HTML, CSS, vanilla JavaScript
- **Deployment:** Gunicorn, Replit-compatible setup

---

## 📦 Installation

### Prerequisites
- Python 3.9 or higher
- A Groq API key

### Setup
```bash
git clone https://github.com/yashdeshkar1510/company-intelligence.git
cd company-intelligence
pip install -r requirements.txt
```

### Environment Variables
Create a local environment file or set the variable in your shell:

```bash
GROQ_API_KEY=your_groq_api_key_here
```

---

## ▶️ Usage

Run the app locally:

```bash
python app.py
```

Then open the local Flask URL in your browser, enter a company website, and click **Enrich Company**.

### Sample workflow
1. Enter `https://stripe.com` or another company site.
2. Click **Enrich Company**.
3. Wait for the analysis to finish.
4. Review the extracted company profile and outreach opener.

---

## 🔌 API Documentation

### `GET /`
Returns the main dashboard page.

### `POST /enrich`
Accepts JSON input:

```json
{
  "url": "https://example.com",
  "website_name": "Example"
}
```

Returns enriched company data as JSON.

### `GET /results`
Returns all enriched results currently stored in memory.

### `POST /clear`
Clears all stored results from memory.

---

## 📁 Project Structure

```text
company-intelligence/
├── app.py
├── Procfile
├── requirements.txt
├── runtime.txt
├── README.md
├── static/
│   └── css/
│       └── style.css
└── templates/
    └── index.html
```

---

## 📓 Google Colab

The backend logic was originally prototyped in Colab and then converted into the Flask app. The same enrichment pipeline is preserved in the production version so the core behavior stays consistent across environments.

---

## 🧪 Testing

There are no dedicated automated tests in the repository yet, but you can validate the app by:

1. Running the Flask server locally.
2. Submitting a known company URL.
3. Confirming that `/results` returns the newly enriched item.
4. Testing the **Clear** action and verifying the dashboard resets.

---

## 🚀 Deployment

This project is ready for common Python hosting platforms.

### Required runtime config
- `Procfile` for the web process
- `runtime.txt` for the Python version
- `GROQ_API_KEY` set in the deployment environment

### Gunicorn command
The app is designed to run with Gunicorn in production.

---

## 🔐 Environment Variables

| Variable | Description |
| --- | --- |
| `GROQ_API_KEY` | Required API key for the Groq client |

Never commit your API key into source control. Use environment variables or your hosting provider’s secret manager instead.

---

## 🤝 Contributing

Contributions are welcome. If you extend the scraper, improve the prompts, or add tests, keep the enrichment output stable and maintain the existing API routes.

---

## 📄 License

This project is licensed under the MIT License.

---

## 📬 Contact

Built for the AI & Automation Developer Hackathon.

If you want to reach out, use the repository or the live demo linked above.