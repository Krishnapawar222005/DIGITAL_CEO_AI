def compare_competitors(industry: str, product_type: str) -> dict:
    """Mock database that compares top competitors in given product types."""
    normalized_ind = industry.lower().strip()
    normalized_prod = product_type.lower().strip()
    
    competitors = []
    
    if "saas" in normalized_ind or "software" in normalized_ind:
        competitors = [
            {"name": "Incumbent Enterprise Co.", "market_share_pct": 45.0, "pricing": "High Tier ($$$$)", "strength": "Large enterprise network, comprehensive integration", "weakness": "Slow setup, legacy interface, expensive customization"},
            {"name": "Agile Cloud Startup", "market_share_pct": 15.0, "pricing": "Mid Tier ($$)", "strength": "Modern UI, speedy setup, developer friendly", "weakness": "Fewer deep legacy integrations, smaller support team"},
            {"name": "OpenSource Alternative", "market_share_pct": 8.0, "pricing": "Free/Developer Tier ($)", "strength": "Self-hostable, infinite customization, community backing", "weakness": "No official SLA, high server/admin maintenance overhead"}
        ]
    elif "e-commerce" in normalized_ind or "retail" in normalized_ind:
        competitors = [
            {"name": "Global Retail Giant", "market_share_pct": 55.0, "pricing": "Ultra-Low ($)", "strength": "Unmatched logistical scale, Prime shipping speed", "weakness": "High seller commissions, low personalization, platform dependency"},
            {"name": "Niche Shopify Brand", "market_share_pct": 10.0, "pricing": "Premium ($$$)", "strength": "Loyal brand community, unique high-quality products", "weakness": "High customer acquisition costs (CAC), logistics scaling challenges"},
            {"name": "Regional Discount Store", "market_share_pct": 20.0, "pricing": "Low Tier ($$)", "strength": "Localized marketing, strong local delivery networks", "weakness": "Limited geographical presence, weak technological infrastructure"}
        ]
    else:
        # Fallback default competitors
        competitors = [
            {"name": "Market Leader", "market_share_pct": 50.0, "pricing": "Premium ($$$)", "strength": "High brand equity, capital resources", "weakness": "Complacency, slower response to niche demands"},
            {"name": "Challenger Brand", "market_share_pct": 20.0, "pricing": "Competitive ($$)", "strength": "Fast innovation cycles, focused offerings", "weakness": "Smaller distribution network, customer trust threshold"},
            {"name": "Niche Specialist", "market_share_pct": 5.0, "pricing": "High Tier ($$$$)", "strength": "Deep expertise, customized services", "weakness": "High cost base, difficult to scale"}
        ]
        
    return {
        "industry": industry,
        "product_type": product_type,
        "competitors": competitors
    }

def generate_swot(company_concept: str, industry: str) -> dict:
    """Generates SWOT points based on the concept and industry."""
    normalized_ind = industry.lower().strip()
    
    # Custom SWOT based on industry
    if "saas" in normalized_ind:
        strengths = [
            "High recurring revenue potential (MRR/ARR)",
            "Scalable software infrastructure with low marginal delivery cost",
            "Ability to rapidly deploy new updates and features based on feedback"
        ]
        weaknesses = [
            "High initial Customer Acquisition Cost (CAC)",
            "Critical dependency on data security, cloud availability, and uptime SLAs",
            "Difficulty maintaining customer retention/combating churn in crowded spaces"
        ]
        opportunities = [
            "Integrating generative AI tools for user workflow automation",
            "Expanding into underserved international developer/SMB markets",
            "Up-selling premium features or enterprise security packages"
        ]
        threats = [
            "Rapid technological obsolescence by larger tech platforms building built-in tools",
            "Pricing pressure due to low-cost or open-source alternatives",
            "Data privacy regulation tightening (GDPR, CCPA) increasing legal compliance costs"
        ]
    elif "e-commerce" in normalized_ind:
        strengths = [
            "Direct-to-consumer relationship bypassing retail middle-men",
            "Data collection on customer preferences and buying behavior",
            "Lower overhead compared to brick-and-mortar physical stores"
        ]
        weaknesses = [
            "High shipping fees, inventory risk, and complex return logistics",
            "Low profit margins due to intense price competition",
            "Dependency on major ad channels (Facebook, Google, TikTok) for customer traffic"
        ]
        opportunities = [
            "Leveraging social commerce and live video selling trends",
            "Subscription box offerings to stabilize monthly cash flow",
            "Personalized packaging and ecological/green sustainability brand positioning"
        ]
        threats = [
            "Ad network updates making customer tracking and targeting more expensive",
            "Supply chain disruptions and rising courier or freight costs",
            "Amazon/EBay copying hot products and undercutting pricing"
        ]
    else:
        # Generic SWOT fallback
        strengths = [
            "Agile decision making and speedy execution compared to incumbents",
            "Strong vision and alignment with modern digital consumer habits",
            "Low legacy operational overhead allowing for cost flexibility"
        ]
        weaknesses = [
            "Limited early capital reserves and cash runway",
            "Lack of established brand recognition and consumer trust",
            "High resource constraints on key founders/hired talent"
        ]
        opportunities = [
            "Capturing a specific underserved niche segment of the market",
            "Strategic partnerships with related service providers",
            "Utilizing viral content and community-led growth strategies"
        ]
        threats = [
            "Competitors with deep pockets copying core value propositions",
            "Macroeconomic shifts reducing consumer or enterprise spending",
            "Unforeseen regulatory changes locking down access to key markets"
        ]
        
    return {
        "concept": company_concept,
        "industry": industry,
        "swot": {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "opportunities": opportunities,
            "threats": threats
        }
    }
