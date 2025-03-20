document.getElementById("analyze-btn").addEventListener("click", async function () {
    const responseDiv = document.getElementById("response");
    responseDiv.innerHTML = "⏳ Fetching domains from GoDaddy Auctions...";

    try {
        // ✅ Step 1: Scrape Domains One-by-One
        const domains = await scrapeGoDaddyDomains();

        if (domains.length === 0) {
            responseDiv.innerHTML = "❌ No domains found!";
            return;
        }

        responseDiv.innerHTML = `✅ Found ${domains.length} domains. Analyzing one by one...`;

        // ✅ Step 2: Analyze & Display SEO Results One-by-One
        await analyzeDomainsSequentially(domains);

        responseDiv.innerHTML = "✅ All domains analyzed!";
    } catch (error) {
        console.error("Error:", error);
        responseDiv.innerHTML = "❌ Error: Unable to process domains.";
    }
});

// ✅ Function to Scrape Domains from GoDaddy Auctions
async function scrapeGoDaddyDomains() {
    return new Promise((resolve, reject) => {
        chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
            if (!tabs || tabs.length === 0) {
                console.error("❌ No active tab found! Open GoDaddy Auctions first.");
                alert("⚠️ Open GoDaddy Auctions first, then try again!");
                reject("No active tab.");
                return;
            }

            console.log("✅ Found active tab:", tabs[0]);

            chrome.scripting.executeScript(
                {
                    target: { tabId: tabs[0].id },
                    func: () => {
                        try {
                            let elements = document.querySelectorAll("div[data-cy='domainName']");
                            let domains = Array.from(elements).map(el => el.textContent.trim().toLowerCase());

                            console.log("✅ Scraped Domains:", domains);
                            return domains;
                        } catch (error) {
                            console.error("❌ Scraping Error:", error);
                            return [];
                        }
                    }
                },
                (injectionResults) => {
                    if (chrome.runtime.lastError) {
                        console.error("❌ Script Execution Error:", chrome.runtime.lastError);
                        reject("Error executing script.");
                    } else if (!injectionResults || injectionResults.length === 0 || !injectionResults[0].result.length) {
                        console.error("❌ No results from script execution. Check selectors.");
                        alert("⚠️ No domains found! GoDaddy might have updated their website.");
                        reject("No data scraped.");
                    } else {
                        console.log("✅ Scraped Domains:", injectionResults[0].result);
                        resolve(injectionResults[0].result || []);
                    }
                }
            );
        });
    });
}

// ✅ Function to Analyze Domains One-by-One and Display Results Immediately
async function analyzeDomainsSequentially(domains) {
    for (let i = 0; i < domains.length; i++) {
        const domain = domains[i];

        console.log(`⏳ Processing ${domain} (${i + 1}/${domains.length})...`);
        document.getElementById("response").innerHTML = `🔍 Analyzing ${domain}... (${i + 1}/${domains.length})`;

        // ✅ Analyze Domain
        const analysis = await analyzeDomain(domain);

        // ✅ Wait to allow GoDaddy elements to load before updating UI
        await new Promise(resolve => setTimeout(resolve, 1000));

        // ✅ Display SEO insights **below the domain name in a new row**
        appendAnalysisToDomain(domain, analysis);
    }

    document.getElementById("response").innerHTML = "✅ All domains analyzed!";
}

// ✅ Function to Append SEO Analysis Below the Domain Name
async function appendAnalysisToDomain(domain, analysis) {
    // ✅ Find all domain elements inside GoDaddy's page
    const domainElements = document.querySelectorAll("td.domain-name div.ellipses.domain");

    let found = false;

    domainElements.forEach((el) => {
        let domainText = el.textContent.trim().toLowerCase();
        let lookupDomain = domain.trim().toLowerCase();

        if (domainText === lookupDomain) {
            // ✅ Get the closest <td class="domain-name"> container
            let parentTd = el.closest("td.domain-name");

            if (!parentTd) return;

            let existingAnalysis = parentTd.querySelector(".seo-analysis-container");

            // ✅ If analysis does not exist, create it
            if (!existingAnalysis) {
                let resultCell = document.createElement("span");
                resultCell.classList.add("seo-analysis-container");
                resultCell.style.color = "green";
                resultCell.style.fontWeight = "bold";
                resultCell.style.marginLeft = "10px"; // ✅ Space between domain & analysis
                resultCell.textContent = `🔍 ${analysis}`;

                // ✅ Append **inside** the <td> next to domain text
                row.querySelector("td.domain-name div.ellipses.domain").appendChild(resultCell);

                found = true;
            }
        }
    });

    if (!found) {
        console.error(`❌ Could not find element for domain: ${domain}`);

        // ✅ Use MutationObserver to check when domains load
        const observer = new MutationObserver((mutations, obs) => {
            appendAnalysisToDomain(domain, analysis);
            obs.disconnect(); // Stop observing after attaching analysis
        });

        observer.observe(document.body, { childList: true, subtree: true });

        // ✅ Retry after delay (Fixes missing elements on slow load)
        setTimeout(() => {
            appendAnalysisToDomain(domain, analysis);
        }, 1000);
    }
}


// ✅ Function to Send Domain to Flask API for Analysis
async function analyzeDomain(domain) {
    try {
        const response = await fetch("http://127.0.0.1:5000/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ domain })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const data = await response.json();
        return data.analysis.replace(/\n/g, " ");
    } catch (error) {
        console.error(`Error analyzing ${domain}:`, error);
        return "❌ Error analyzing domain";
    }
}
