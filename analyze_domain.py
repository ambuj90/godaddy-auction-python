import requests
import openai
import json

# Step 1: Set your OpenAI API key securely
OPENAI_API_KEY = "your-openai-api-key"  # Replace with your actual API key
openai.api_key = OPENAI_API_KEY

# Step 2: Get domain input from the user
domain = input("Enter the domain to analyze (e.g., https://exhalewell.com): ")

# Step 3: Use a predefined backlinks response instead of fetching from API
mock_backlinks_response = {
    "status": "success",
    "url": domain,
    "domainRating": 70,
    "urlRating": 15,
    "backlinks": 310800,
    "refdomains": 8701,
    "dofollowBacklinks": 41,
    "dofollowRefdomains": 48,
    "backlinksList": [
        {"url": "https://www.mercurynews.com/2025/01/17/best-delta-8-brands-ranked-by-quality-safety-potency/", "title": "Best Delta-8 Brands Ranked By Quality, Safety, Potency", "domain_rating": 88, "target_url": f"{domain}/shop/buy-delta-8-products", "anchor": "Explore the best-priced Delta-8 products at Exhale Wellness today", "summary": " ."},
        {"url": "https://upcyclestitches.com/sashiko/", "title": "How to Start Sashiko | A tutorial from Sashiko Artisans", "domain_rating": 45, "target_url": f"{domain}/thca-vape-cartridge/", "anchor": "visit this website for THCA", "summary": "activity, although if you want to really relax you could to get the best products for this . Well, let"}
    ]
}

# Step 4: Fetch historical HTML snapshots from Wayback Machine
def fetch_wayback(domain):
    wayback_url = f"https://ai.kadeventures.com/api/v1/domain/wayback?domain={domain}"
    response = requests.get(wayback_url)
    return response.json() if response.status_code == 200 else {}

# Step 5: Get API responses
wayback_data = fetch_wayback(domain)

# Step 6: Extract relevant data
backlinks_list = mock_backlinks_response.get("backlinksList", [])
historical_data = wayback_data.get("history", [])

# Step 7: Format data for OpenAI analysis
backlinks_text = "\n".join([
    f"Anchor: {b.get('anchor', 'N/A')} | Domain Rating: {b.get('domain_rating', 'N/A')} | URL: {b.get('url', 'N/A')}" 
    for b in backlinks_list
])

html_snapshots = "\n".join([
    f"Year: {h.get('timestamp', 'N/A')} | Content Preview: {h.get('htmlContent', 'N/A')[:300]}" 
    for h in historical_data
])

# Step 8: Prepare prompt for AI analysis
prompt = f"""
Summarize the backlink trends and niche evolution for the given domain.

### Backlinks Data:
{backlinks_text}

### Historical Website Content:
{html_snapshots}

Provide a short, precise analysis (max 3-4 sentences):
- Strength of backlink profile
- SEO ranking potential
- Any major niche or branding shifts
"""

# Step 9: Call OpenAI API for Analysis
response = openai.ChatCompletion.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": "You are an SEO expert providing short and precise insights."},
        {"role": "user", "content": prompt}
    ]
)

# Step 10: Print the AI Analysis Results
print("🔍 AI Analysis Summary:")
print(response["choices"][0]["message"]["content"])
