from flask import Flask, request, jsonify
import requests
import openai
from flask_cors import CORS  # Import CORS to fix Chrome extension request issues

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Allow API calls from Chrome Extensions

# OpenAI API Key (Replace with your own securely)
OPENAI_API_KEY = "you key"
openai.api_key = OPENAI_API_KEY

# ✅ Route to check if the server is running
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Flask server is running!"})

# ✅ Fetch Wayback Machine Data
def fetch_wayback(domain):
    wayback_url = f"https://ai.kadeventures.com/api/v1/domain/wayback?domain={domain}"
    response = requests.get(wayback_url)
    return response.json() if response.status_code == 200 else {}

# ✅ Main API route to analyze SEO data
@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()  # Ensure request body is properly received
        domain = data.get("domain", "")

        if not domain:
            return jsonify({"error": "No domain provided"}), 400

        # Mock Backlinks Data (Replace with API call if needed)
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
                {
                    "url": "https://www.mercurynews.com/2025/01/17/best-delta-8-brands-ranked-by-quality-safety-potency/",
                    "title": "Best Delta-8 Brands Ranked By Quality, Safety, Potency",
                    "domain_rating": 88, "target_url": f"{domain}/shop/buy-delta-8-products",
                    "anchor": "Explore the best-priced Delta-8 products at Exhale Wellness today",
                    "summary": " ."
                }
            ]
        }

        # Get Wayback Machine Data
        wayback_data = fetch_wayback(domain)

        # Format Data
        backlinks_list = mock_backlinks_response.get("backlinksList", [])
        historical_data = wayback_data.get("history", [])

        backlinks_text = "\n".join([
            f"Anchor: {b.get('anchor', 'N/A')} | Domain Rating: {b.get('domain_rating', 'N/A')} | URL: {b.get('url', 'N/A')}"
            for b in backlinks_list
        ])

        html_snapshots = "\n".join([
            f"Year: {h.get('timestamp', 'N/A')} | Content Preview: {h.get('htmlContent', 'N/A')[:300]}"
            for h in historical_data
        ])

        # Prepare AI Prompt
        prompt = f"""
        Conduct an in-depth SEO analysis of {domain}.
        Identify niche evolution, backlink patterns, domain authority shifts, and branding changes.

        ### Backlinks Data:
        {backlinks_text}

        ### Historical Website Content:
        {html_snapshots}

        Provide a short, crisp analysis.
        """

        # Get OpenAI Analysis
        ai_response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "system", "content": "You are an SEO expert providing short and precise insights."},
                      {"role": "user", "content": prompt}]
        )

        return jsonify({"analysis": ai_response["choices"][0]["message"]["content"]})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
