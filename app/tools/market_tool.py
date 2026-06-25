import re

def get_market_data(industry: str, region: str) -> dict:
    """Mock database of market dynamics and regional considerations."""
    normalized_ind = industry.lower().strip()
    normalized_reg = region.lower().strip()
    
    # Standard regional parameters
    regions = {
        "us": {
            "market_size_factor": 1.5,
            "growth_rate_modifier": 0.0,
            "currency": "USD",
            "demographics": "High purchasing power, mature digital infrastructure, competitive acquisition costs.",
            "regulatory_landscape": "Strict data privacy (CCPA/FTC), complex state-by-state compliance, high legal costs.",
            "cultural_factors": "Early adopters, high value on customer service, subscription fatigue."
        },
        "india": {
            "market_size_factor": 0.8,
            "growth_rate_modifier": 0.05,
            "currency": "INR",
            "demographics": "Massive middle class, high mobile penetration, price-sensitive consumers, high volume.",
            "regulatory_landscape": "Evolving data laws (DPDP Act), UPI dominance, favorable startup policies.",
            "cultural_factors": "Value-conscious, trust-driven purchasing, localization is critical."
        },
        "global": {
            "market_size_factor": 2.0,
            "growth_rate_modifier": 0.02,
            "currency": "USD",
            "demographics": "Highly fragmented, diverse digital maturity, varied purchasing power.",
            "regulatory_landscape": "Complex international compliances (GDPR, HIPAA, etc.).",
            "cultural_factors": "Requires multi-language support, globalized messaging."
        }
    }
    
    # Default to global if region is not explicitly found
    reg_data = regions.get("us" if "us" in normalized_reg or "united states" in normalized_reg else ("india" if "india" in normalized_reg else "global"))
    
    # Base industries
    industries = {
        "saas": {
            "base_size_billon": 197.2,
            "cagr": 0.18,
            "target_audience": "B2B, Mid-market, Enterprises",
            "key_drivers": "AI automation, Remote work, Cloud migration, Cost efficiency",
            "barriers": "High churn, customer acquisition cost (CAC), data security concerns"
        },
        "e-commerce": {
            "base_size_billon": 8.1,
            "cagr": 0.12,
            "target_audience": "B2C, Gen Z, Millennials, D2C",
            "key_drivers": "Social commerce, Mobile shopping, Fast delivery, Personalization",
            "barriers": "Logistics overhead, high product return rates, digital ad inflation"
        },
        "edtech": {
            "base_size_billon": 125.0,
            "cagr": 0.14,
            "target_audience": "Students, Professionals, K-12, Corporates",
            "key_drivers": "Skill gap, Continuous learning, Upskilling, Interactive AI tutors",
            "barriers": "Customer retention, long sales cycles for institutions, screen fatigue"
        },
        "fintech": {
            "base_size_billon": 226.3,
            "cagr": 0.20,
            "target_audience": "Underbanked population, SME businesses, Retail investors",
            "key_drivers": "Alternative credit scoring, UPI/Digital wallets, Neo-banking, AI fraud detection",
            "barriers": "Heavy regulatory oversight, cyber security threats, high trust threshold"
        },
        "ai": {
            "base_size_billon": 150.2,
            "cagr": 0.35,
            "target_audience": "Developer communities, Enterprises, Content creators",
            "key_drivers": "LLM integrations, Productivity gains, Data analysis automation",
            "barriers": "Compute costs, hardware bottlenecks, accuracy & hallucination risks"
        }
    }
    
    # Match industry
    ind_match = "global"
    for k in industries.keys():
        if k in normalized_ind:
            ind_match = k
            break
            
    if ind_match != "global":
        ind_data = industries[ind_match]
    else:
        # Fallback simulation
        ind_data = {
            "base_size_billon": 45.0,
            "cagr": 0.10,
            "target_audience": "General B2C/B2B consumer",
            "key_drivers": "Digitalization, operational efficiency, modern consumer demand",
            "barriers": "Market education, entry barrier, unit economics"
        }
        
    calculated_size = round(ind_data["base_size_billon"] * reg_data["market_size_factor"], 2)
    calculated_cagr = round(ind_data["cagr"] + reg_data["growth_rate_modifier"], 2)
    
    return {
        "industry": industry,
        "region": region,
        "market_size_billions": calculated_size,
        "growth_rate_cagr": calculated_cagr,
        "currency": reg_data["currency"],
        "target_audience": ind_data["target_audience"],
        "key_drivers": ind_data["key_drivers"],
        "barriers": ind_data["barriers"],
        "regional_demographics": reg_data["demographics"],
        "regulatory_risk": reg_data["regulatory_landscape"],
        "cultural_nuance": reg_data["cultural_factors"]
    }
