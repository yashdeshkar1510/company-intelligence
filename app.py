"""
Company Intelligence Dashboard – Flask Backend
Uses Groq API for AI analysis.
Same robust pipeline as the final Colab notebook.
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import requests
from bs4 import BeautifulSoup
import trafilatura
import html2text
import json
import re
import time
from urllib.parse import urljoin, urlparse
from groq import Groq

app = Flask(__name__)
CORS(app)

# ========= CONFIG =========
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY environment variable is required")
client = Groq(api_key=GROQ_API_KEY)

# In-memory storage (will be lost on server restart, but fine for demo)
results_store = []

# ========= HELPERS (same as Colab) =========
def clean_text(text):
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s@.,;:!?()\-\'#]', '', text)
    return text.strip()

def domain_to_name(url):
    if url.startswith('http'):
        url = url.split('//')[-1].split('/')[0]
    url = re.sub(r'^www\.', '', url)
    url = re.sub(r'\.(com|org|net|io|co)(\.[a-z]{2})?$', '', url)
    parts = re.split(r'[-._]', url)
    parts = [re.sub(r'([a-z])([A-Z])', r'\1 \2', part) for part in parts]
    parts = [part.capitalize() for part in parts if part]
    return ' '.join(parts)

def extract_emails(text):
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return list(set(re.findall(email_pattern, text)))[:3]

def extract_phones(text):
    patterns = [
        r'\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}',
        r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}',
        r'\d{3}[-.\s]\d{3}[-.\s]\d{4}',
        r'\d{3}\.\d{3}\.\d{4}',
        r'\d{4}\s?\d{3}\s?\d{3,4}',
    ]
    phones = []
    for p in patterns:
        phones.extend(re.findall(p, text))
    return list(set(phones))[:5]

def score_phone(phone):
    score = 0
    if re.match(r'^\(\d{3}\)', phone):
        score += 3
    elif re.match(r'^\+\d{1,3}', phone):
        score += 2
    if '-' in phone:
        score += 1
    if re.search(r'800|888|877|866|855|844|833', phone):
        score += 2
    return score

def best_business_phone(phones):
    valid = [p for p in phones if is_valid_phone(p)]
    if not valid:
        return None
    valid.sort(key=score_phone, reverse=True)
    return valid[0]

def is_valid_phone(phone):
    digits_only = re.sub(r'\D', '', phone)
    if not re.match(r'^\d{10,15}$', digits_only):
        return False
    if not (phone.startswith('+') or re.search(r'[()\-.\s]', phone)):
        return False
    return True

def is_valid_address(addr):
    if not addr or len(addr) < 10 or len(addr) > 150:
        return False
    if not re.search(r'\b[A-Z]{2}\s+\d{5}(?:-\d{4})?\b', addr):
        return False
    if not re.search(r'\d{1,5}\s+\w+', addr):
        return False
    return True

def extract_address(text):
    p1 = r'\d{1,5}\s+[\w\s\.]+?(?:Street|St|Avenue|Ave|Road|Rd|Blvd|Drive|Dr|Lane|Ln|Way|Ct|Plaza|Plz)\.?[,\s]+(?:Suite|Ste|Apt|Unit|#)\s*\w+[,\s]+[\w\s\.]+?[,\s]+[A-Z]{2}\s+\d{5}(?:-\d{4})?'
    p2 = r'\d{1,5}\s+[\w\s\.]+?(?:Street|St|Avenue|Ave|Road|Rd|Blvd|Drive|Dr|Lane|Ln|Way|Ct|Plaza|Plz)\.?[,\s]+[\w\s\.]+?[,\s]+[A-Z]{2}\s+\d{5}(?:-\d{4})?'
    p3 = r'\d{1,5}\s+[\w\s\.]+?(?:Street|St|Avenue|Ave|Road|Rd|Blvd|Drive|Dr|Lane|Ln|Way|Ct|Plaza|Plz)\.?\s*(?:Suite|Ste|Apt|Unit|#)?\s*\w*[,\s]+[\w\s\.]+?[,\s]+[A-Z]{2}\s+\d{5}(?:-\d{4})?'
    for pattern in [p1, p2, p3]:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            addr = match.group(0).strip()
            addr = re.sub(r'\s+', ' ', addr)
            if is_valid_address(addr):
                return addr
    return ""

def extract_address_fallback(text):
    lines = text.split('\n')
    capture = False
    captured = []
    for line in lines:
        if re.search(r'\baddress\b', line, re.IGNORECASE):
            capture = True
            captured.append(line)
            continue
        if capture:
            if re.match(r'^\s*$', line) or len(captured) >= 3:
                break
            captured.append(line)
    if captured:
        candidate = ' '.join(captured)
        addr = extract_address(candidate)
        if addr:
            return addr
    return ""

def find_pages(base_url, headers):
    keywords = ['about', 'contact', 'service', 'product', 'company', 'team', 'solution']
    found = set()
    for sm in ['sitemap.xml', 'sitemap_index.xml']:
        try:
            resp = requests.get(urljoin(base_url, sm), headers=headers, timeout=8)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'xml' if 'xml' in resp.headers.get('content-type','') else 'html.parser')
                for loc in soup.find_all('loc'):
                    url = loc.text
                    if any(k in url.lower() for k in keywords):
                        found.add(url)
                if found:
                    break
        except:
            continue
    if not found:
        try:
            resp = requests.get(base_url, headers=headers, timeout=10)
            soup = BeautifulSoup(resp.text, 'html.parser')
            for link in soup.find_all('a', href=True):
                full = urljoin(base_url, link['href'])
                if urlparse(base_url).netloc in full:
                    if any(k in full.lower() for k in keywords):
                        found.add(full)
        except:
            pass
    pages = list(found)[:5]
    if base_url not in pages:
        pages.insert(0, base_url)
    return pages

def scrape_page(url, headers):
    try:
        r = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        for el in soup.find_all(['script', 'style', 'noscript', 'iframe']):
            el.decompose()
        text = soup.get_text(separator=' ', strip=True)
        return clean_text(text)
    except:
        pass
    try:
        dl = trafilatura.fetch_url(url)
        if dl:
            txt = trafilatura.extract(dl, include_comments=False, include_tables=False)
            if txt:
                return clean_text(txt)
    except:
        pass
    try:
        r = requests.get(url, headers=headers, timeout=15)
        h = html2text.HTML2Text()
        h.ignore_links = True
        h.ignore_images = True
        return clean_text(h.handle(r.text))
    except:
        pass
    return ""

def generate_outreach(company, service):
    if service and service != 'N/A':
        return f"Hi team, I noticed {company} specializes in {service}. I'd love to explore how we can help you scale that further."
    else:
        return f"Hi team, I came across {company} and was impressed by your work. I'd love to discuss a potential collaboration that could drive mutual growth."

def create_fallback(url, emails=None, phones=None, address=None):
    domain = url.split('//')[-1].split('/')[0].replace('www.', '')
    name = domain_to_name(domain)
    valid_phone = best_business_phone(phones) if phones else None
    if address and not is_valid_address(address):
        address = None
    return {
        "website_name": name,
        "company_name": name,
        "address": address or "N/A",
        "mobile_number": valid_phone or "N/A",
        "mail": [e for e in (emails or []) if e and '@' in e],
        "core_service": "N/A",
        "target_customer": "N/A",
        "probable_pain_point": "N/A",
        "outreach_opener": generate_outreach(name, None)
    }

# ========= REQUIRED FUNCTION (same as Colab) =========
def enrich_company(url: str) -> dict:
    print(f"\n🔍 Enriching {url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    pages = find_pages(url, headers)
    print(f"  📑 Scraping {len(pages)} pages...")
    scraped = []
    for page_url in pages:
        time.sleep(0.8)
        text = scrape_page(page_url, headers)
        if text and len(text) > 50:
            scraped.append(text)
    
    combined = ' '.join(scraped)
    if not combined:
        return create_fallback(url)
    
    emails = extract_emails(combined)
    phones = extract_phones(combined)
    selected_phone = best_business_phone(phones)
    address = extract_address(combined) or extract_address_fallback(combined)
    if address and not is_valid_address(address):
        address = ""
    
    prompt = f"""Analyze this website content and extract the fields.
Only use information explicitly stated. If a field is not found, use "N/A" for text fields or [] for the mail array. Never invent data.

Website URL: {url}
Content (first 6000 chars):
{combined[:6000]}

Return ONLY a JSON object with these keys:
{{
    "website_name": "brand name of the website (human-readable, not the domain)",
    "company_name": "official company name",
    "address": "full physical address or N/A",
    "mobile_number": "phone number or N/A",
    "mail": ["email1", "email2"],
    "core_service": "primary service or product they sell",
    "target_customer": "who they serve (industries, customer types)",
    "probable_pain_point": "a likely business challenge their customers face",
    "outreach_opener": "A professional cold outreach message (1-2 sentences). NEVER use 'N/A'. NEVER copy website text. Mention their service and suggest a concrete value. Write as if you are reaching out to them."
}}"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a precise business analyst. Return only valid JSON. Never make up data. Never use 'N/A' for outreach_opener."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=1200
        )
        raw = response.choices[0].message.content.strip()
        if '```json' in raw:
            raw = raw.split('```json')[1].split('```')[0]
        elif '```' in raw:
            raw = raw.split('```')[1].split('```')[0]
        start = raw.find('{')
        end = raw.rfind('}') + 1
        if start >= 0 and end > start:
            raw = raw[start:end]
        result = json.loads(raw)
    except Exception as e:
        print(f"  ⚠️ AI error: {e}")
        return create_fallback(url, emails, phones, address)
    
    # Override with direct extractions
    if emails:
        result['mail'] = emails
    if selected_phone:
        result['mobile_number'] = selected_phone
    if address:
        result['address'] = address
    
    # Validate AI's address
    if result.get('address', 'N/A') != 'N/A' and not is_valid_address(result['address']):
        result['address'] = 'N/A'
    
    # Clean mail
    if isinstance(result.get('mail'), list):
        result['mail'] = [e for e in result['mail'] if isinstance(e, str) and '@' in e and e.lower() != 'n/a']
    else:
        result['mail'] = []
    
    # Defaults
    website_name_fallback = domain_to_name(url)
    defaults = {
        "website_name": website_name_fallback,
        "company_name": "N/A",
        "address": "N/A",
        "mobile_number": "N/A",
        "mail": [],
        "core_service": "N/A",
        "target_customer": "N/A",
        "probable_pain_point": "N/A",
        "outreach_opener": generate_outreach(result.get('company_name', website_name_fallback),
                                            result.get('core_service', 'N/A'))
    }
    for k, v in defaults.items():
        if k not in result or not result[k]:
            if k == 'address' and result.get('address', 'N/A') != 'N/A':
                continue
            if k == 'mobile_number' and result.get('mobile_number', 'N/A') != 'N/A':
                continue
            result[k] = v
            if k == 'mail' and emails:
                result[k] = emails
    
    # Final outreach fallback
    opener = result.get('outreach_opener', '')
    if not opener or opener == 'N/A' or re.search(r'Questions\s+about', opener, re.IGNORECASE):
        result['outreach_opener'] = generate_outreach(
            result.get('company_name', website_name_fallback),
            result.get('core_service', 'N/A')
        )
    
    if result['mobile_number'] and not is_valid_phone(result['mobile_number']):
        result['mobile_number'] = "N/A"
    if result.get('address', 'N/A') != 'N/A' and not is_valid_address(result['address']):
        result['address'] = 'N/A'
    
    print(f"✅ Enriched: {result.get('company_name')}")
    return result

# ========= FLASK ROUTES =========
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/enrich', methods=['POST'])
def enrich():
    try:
        data = request.get_json()
        url = data.get('url')
        website_name = data.get('website_name', '')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Normalize URL
        if not url.startswith('http'):
            url = 'https://' + url
        
        result = enrich_company(url)
        
        # Override website_name if provided by user
        if website_name:
            result['website_name'] = website_name
        
        results_store.append(result)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/results', methods=['GET'])
def get_results():
    return jsonify(results_store)

@app.route('/clear', methods=['POST'])
def clear():
    global results_store
    results_store = []
    return jsonify({'message': 'All results cleared'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)