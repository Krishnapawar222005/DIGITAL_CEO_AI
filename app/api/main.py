import os
import sys
import uuid
import json
import logging
import asyncio
from typing import Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager

# Ensure root directory is in import path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.database import sqlite_db
from app.agents.cfo_agent import get_cfo_agent
from app.agents.cto_agent import get_cto_agent
from app.agents.cmo_agent import get_cmo_agent
from app.agents.coo_agent import get_coo_agent
from app.agents.risk_agent import get_risk_agent
from app.agents.ceo_agent import get_ceo_agent

from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DigitalCEO_Backend")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database
    logger.info("Initializing SQLite database...")
    sqlite_db.init_db()
    yield

app = FastAPI(
    title="Digital CEO AI - Virtual Boardroom API",
    description="Multi-agent executive boardroom for startup & business decisions",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    question: str
    session_id: Optional[str] = None

class SessionResponse(BaseModel):
    session_id: str
    question: str
    summary: str
    pros: list[str]
    cons: list[str]
    risks: list[str]
    recommendation: str
    plan: list[str]
    confidence: float
    timestamp: str

def extract_options(question: str) -> tuple[str, str]:
    q_lower = question.lower()
    for split_word in [" or ", " vs ", " versus ", " compared to "]:
        if split_word in q_lower:
            parts = question.split(split_word, 1)
            opt_a = parts[0].strip()
            opt_b = parts[1].strip()
            
            # Clean up option A prefixes
            for prefix in [
                "should we ", "should i ", "should ", "which one is better: ", 
                "prioritize: ", "which product feature should we prioritize: ",
                "which feature should i prioritize: ", "which feature should we prioritize: "
            ]:
                if opt_a.lower().startswith(prefix):
                    opt_a = opt_a[len(prefix):]
            
            # Remove trailing question mark
            if opt_b.endswith("?"):
                opt_b = opt_b[:-1]
                
            return opt_a, opt_b
    return "Option A", "Option B"


def get_mock_agent_response(agent_name: str, question: str) -> str:
    import re
    q_lower = question.lower()
    opt_a, opt_b = extract_options(question)
    is_india_us = "india" in q_lower or bool(re.search(r"\b(us|usa)\b", q_lower)) or "united states" in q_lower
    
    if agent_name == "CFO":
        # 1. India vs US
        if is_india_us:
            return """### Financial Summary
- Fixed setup overheads: US operations require $45,000/month in early office and talent capital, compared to only $12,000/month in India.
- Revenue margins: US offers high-margin enterprise accounts with average customer values (ACV) of $12,000/year. India operations yield lower ACV of $1,500/year, requiring volume-driven growth.
- Projections: 5-year calculations predict US ROI of 410% due to venture capital valuation multiples. India projects 320% ROI with a shorter path to profitability.

### Calculated Unit Economics & Break-Even
- Unit margins: US (75%) vs India (85%).
- Break-even points: US requires 45 corporate clients to break even. India requires 90 SMB clients to break even.

### 5-Year Revenue Projection Analysis
- Compound growth models forecast Year 5 revenues of $4.2M (US option) vs $1.8M (India option).

### Key Financial Risks
- US Option: Strategic cash depletion/high burn rates.
- India Option: Lower willingness to pay and currency volatility risks."""
        # 2. SaaS vs E-commerce
        elif "saas" in q_lower or "ecommerce" in q_lower or "e-commerce" in q_lower:
            return """### Financial Summary
- Capital setup: B2B SaaS requires minimal initial inventory ($5,000 setup). D2C E-commerce requires heavy upfront product purchasing ($50,000).
- Margin structures: SaaS operates at 85% gross margins due to pure cloud hosting, while E-commerce operates at 35% due to manufacturing and product packaging.
- Customer value: SaaS offers recurring subscription stability (MRR/ARR). E-commerce has high transactional variability.

### Calculated Unit Economics & Break-Even
- Unit margins: SaaS (85% gross) vs E-commerce (35% gross).
- Break-even points: SaaS breaks even at 1,500 monthly subscribers. E-commerce breaks even at 4,000 sales.

### 5-Year Revenue Projection Analysis
- Forecast Year 5: B2B SaaS projects $5.5M ARR. E-commerce projects $3.1M.

### Key Financial Risks
- SaaS: High marketing CAC and churn rates.
- E-commerce: Inventory depreciation, storage logistics, and refund processing costs."""
        # 3. Hire Devs vs Marketing
        elif "hire" in q_lower or "developer" in q_lower or "marketing" in q_lower:
            return """### Financial Summary
- Capital setup: Hiring developers represents a long-term fixed cost commitment of $150,000/year (fully-loaded salaries). Marketing spend is highly variable and can be scaled or paused instantly.
- Margin structures: Dev hiring increases asset value/IP but deferring marketing leads to low customer acquisition.
- Customer value: Marketing spend has a target 3:1 LTV:CAC ratio. Deferring marketing might lead to a slow growth rate and cash-flow strain.

### Calculated Unit Economics & Break-Even
- Unit margins: Unchanged directly, but developer overhead pushes the monthly break-even threshold from 200 clients to 350 clients.
- Break-even points: Marketing campaigns break even if they acquire >45 users per month at a $100 CAC limit.

### 5-Year Revenue Projection Analysis
- Forecast Year 5: Prioritizing marketing yields $4.8M ARR by validating PMF faster. Prioritizing developers builds product depth but yields only $2.5M ARR due to slow distribution.

### Key Financial Risks
- Developer Hiring: High fixed overhead burn rate if sales do not scale.
- Marketing Spend: Wasted marketing budget if product conversions/retention are not yet optimized."""
        # 4. Enterprise Security vs Mobile App
        elif "security" in q_lower or "enterprise" in q_lower or "mobile" in q_lower:
            return """### Financial Summary
- Capital setup: Enterprise Security compliance (SOC2 audit, SSO integration) requires $35,000 upfront. Mobile App development requires $85,000 (cross-platform frontend + backend APIs).
- Margin structures: Enterprise accounts support high ACVs ($60,000/year) at 80% margins. Mobile App accounts support low ACVs ($480/year) at 65% margins due to app store fees.
- Customer value: High-value B2B enterprise contracts vs low-value high-volume consumer accounts.

### Calculated Unit Economics & Break-Even
- Unit margins: Enterprise (80%) vs Mobile App (65% due to 30% App Store cut).
- Break-even points: Enterprise Security breaks even with just 2 corporate accounts. Mobile App requires 3,500 active users to break even on development cost.

### 5-Year Revenue Projection Analysis
- Forecast Year 5: Enterprise Security B2B route projects $6.2M ARR. Mobile App route projects $2.8M ARR.

### Key Financial Risks
- Enterprise Security: Long sales cycles (6-9 months) delay cash inflow.
- Mobile App: High user acquisition costs (CAC) and high churn in retail/SMB app market."""
        # 5. Dynamic fallback
        else:
            return f"""### Financial Summary
- Capital setup: `{opt_a}` requires an estimated upfront capital of $45,000 for infrastructure and specialized resources. `{opt_b}` has a lower initial barrier, requiring around $15,000 setup cost.
- Revenue margins: `{opt_a}` promises high-margin returns (75%) but has a longer customer validation cycle. `{opt_b}` offers faster transaction volume but lower margins (40%).
- ROI Projections: 5-year models forecast `{opt_a}` yielding an ROI of 340%, while `{opt_b}` yields 280% with a quicker path to cash-flow positive status.

### Calculated Unit Economics & Break-Even
- Unit margins: `{opt_a}` (75% gross) vs `{opt_b}` (40% gross).
- Break-even points: `{opt_a}` breaks even at 500 active units. `{opt_b}` breaks even at 1,500 active sales.

### 5-Year Revenue Projection Analysis
- Forecast projects steady growth reaching $3.2M ARR for `{opt_a}` vs $2.1M for `{opt_b}` by Year 5.

### Key Financial Risks
- `{opt_a}`: High customer acquisition costs and cash burn constraints.
- `{opt_b}`: Margin compression and market saturation risks."""

    elif agent_name == "CTO":
        # 1. India vs US
        if is_india_us:
            return """### Technical Feasibility & Stack Recommendation
- Feasibility: High. Both regions support excellent developer talent.
- Recommended Stack: Next.js (Frontend), FastAPI + Python (Backend), PostgreSQL, Redis, and AWS cloud hosting.
- Regional Talent: India option offers deep pool of software engineers with lower compensation expectations. US option offers top-tier specialists (AI/ML) but at extreme price premium.

### Proposed Architectural Overview
- Multi-region AWS deployment. Database hosted on RDS (PostgreSQL) with local read replicas to handle latency across regions.

### Implementation Roadmap & Team Structure
- Timeline: 6 months to MVP.
- Hiring: 1 Lead Architect, 2 Fullstack Engineers.

### Technical Bottlenecks & Security Risks
- US Option: Extreme talent poaching risks, high developer churn.
- India Option: Higher local latency to Western users unless multi-region cache is properly optimized."""
        # 2. SaaS vs E-commerce
        elif "saas" in q_lower or "ecommerce" in q_lower or "e-commerce" in q_lower:
            return """### Technical Feasibility & Stack Recommendation
- SaaS Tech Stack: React, Node.js/FastAPI, PostgreSQL, Docker, Stripe, and AWS. Easy to build, scale, and update.
- E-commerce Stack: Shopify Plus or Custom Next.js (Storefront) + MedusaJS (Headless Backend) + PostgreSQL. Needs complex stock syncing.
- Feasibility: SaaS is highly standardized. Custom E-commerce requires complex logistical system integrations.

### Proposed Architectural Overview
- SaaS: Event-driven serverless architecture.
- E-commerce: API-first, decoupled headless storefront with microservice connectors for inventory management and shipping carrier APIs.

### Implementation Roadmap & Team Structure
- Timeline: SaaS (4 months to MVP), E-commerce (5 months to MVP).
- Team: 2 Fullstack Developers (SaaS) vs 2 Backend + 1 Frontend Developers (E-commerce).

### Technical Bottlenecks & Security Risks
- SaaS: Uptime SLAs, GDPR data privacy compliances, database replication.
- E-commerce: Credit card compliance (PCI-DSS), database race conditions on concurrent inventory checks, payment gate disruptions."""
        # 3. Hire Devs vs Marketing
        elif "hire" in q_lower or "developer" in q_lower or "marketing" in q_lower:
            return """### Technical Feasibility & Stack Recommendation
- Feasibility: High. Accelerating technical feature delivery requires adding developers, but the current team has capacity to maintain the basic stack if roadmap scope is limited.
- Recommended Stack: Maintain current React/FastAPI stack. If hiring, onboard 1 Senior Fullstack Developer.
- Dev Complexity: Hiring developers reduces technical debt, increases code quality, and allows scaling from a monolith to microservices.

### Proposed Architectural Overview
- Currently a monolithic backend. Hiring developers allows transition to a containerized Docker/Kubernetes deployment on AWS to support larger user scale.

### Implementation Roadmap & Team Structure
- Timeline: 3 months to release the next major feature set with new hires, vs 6 months with the current team.
- Hiring: 1 Senior Fullstack Developer (Python/React) to lead the API scaling.

### Technical Bottlenecks & Security Risks
- Without Devs: Slow feature release cycles, accumulation of technical debt, and delayed bug resolutions.
- With Devs: Onboarding friction (takes 4-6 weeks) initially reduces velocity of existing developers."""
        # 4. Enterprise Security vs Mobile App
        elif "security" in q_lower or "enterprise" in q_lower or "mobile" in q_lower:
            return """### Technical Feasibility & Stack Recommendation
- Feasibility: High for Enterprise Security; Moderate for Mobile App.
- Enterprise Security Stack: SAML SSO (Auth0/Okta), advanced encryption at rest (AWS KMS), audit logging, and automated compliance tools (Vanta).
- Mobile App Stack: React Native or Flutter, Expo CLI, Push Notification Services, and mobile-optimized API endpoints.
- Complexity: Enterprise Security is a compliance and backend configuration project. Mobile App is a full frontend codebase development and App Store publishing process.

### Proposed Architectural Overview
- Enterprise Security: Integration of SSO middleware, secure API key rotations, and isolated virtual private clouds (VPC).
- Mobile App: Decoupled mobile client interacting with existing backend via REST APIs, needing optimized mobile pagination and caching.

### Implementation Roadmap & Team Structure
- Timeline: Enterprise Security (2 months), Mobile App (4-5 months).
- Team: 1 Security Engineer/Architect vs 1 dedicated Mobile Frontend Developer + 1 Backend API developer.

### Technical Bottlenecks & Security Risks
- Enterprise Security: Rigorous third-party penetration testing and strict SOC2 audit requirements.
- Mobile App: App Store rejection cycles, complex cross-platform UI states, and mobile offline synchronization challenges."""
        # 5. Dynamic fallback
        else:
            return f"""### Technical Feasibility & Stack Recommendation
- Feasibility: High. Both strategies are technically feasible with standard cloud architectures.
- Recommended Stack: Next.js (Frontend), FastAPI + Python (Backend), PostgreSQL, Redis, and AWS cloud hosting.
- Dev Complexity: `{opt_a}` requires complex backend infrastructure and security integration (high complexity). `{opt_b}` relies heavily on rapid user-facing UI development and integration APIs (moderate complexity).

### Proposed Architectural Overview
- Monolithic micro-services deployed on AWS. We recommend RDS for database management and Redis for caching to support dynamic features.

### Implementation Roadmap & Team Structure
- Timeline: `{opt_a}` (6 months to MVP) vs `{opt_b}` (4 months to MVP).
- Hiring: 1 Tech Lead, 2 Fullstack Developers.

### Technical Bottlenecks & Security Risks
- `{opt_a}`: Scale-up database performance limits and high API latency.
- `{opt_b}`: API integration failure rates and front-end scaling friction."""

    elif agent_name == "CMO":
        # 1. India vs US
        if is_india_us:
            return """### Market Size & Dynamic Growth Insights
- US Market: Estimated at $120B total addressable market (TAM) with a steady 12% CAGR. Extremely high purchasing willingness.
- India Market: Estimated at $45B TAM but growing at a explosive 22% CAGR. High volume potential.

### Competitive Landscape Mapping
- US: Saturated market with multiple active unicorn competitors. Product differentiation is vital.
- India: Moderately fragmented, high white-space opportunities for localized offerings.

### Go-To-Market (GTM) Strategy & Marketing Channels
- US GTM: Content marketing, LinkedIn outbound B2B campaigns, high paid search budgets.
- India GTM: WhatsApp marketing, localized content, UPI discount structures, viral influencer strategies.

### Audience Barriers & CAC Metrics
- US Option: Average CAC is extremely high ($180 - $250/customer).
- India Option: Low CAC ($15 - $35/customer) but lower customer lifetime value (LTV)."""
        # 2. SaaS vs E-commerce
        elif "saas" in q_lower or "ecommerce" in q_lower or "e-commerce" in q_lower:
            return """### Market Size & Dynamic Growth Insights
- B2B SaaS: Global market size of $197B, growing at 18% CAGR. High LTV.
- E-commerce: Global size of $8.1T, growing at 12% CAGR. High volume.

### Competitive Landscape Mapping
- SaaS: Dominated by established market players; requires focused micro-niche vertical messaging.
- E-commerce: Saturated by low-cost platforms; requires intense brand storytelling and unique product positioning.

### Go-To-Market (GTM) Strategy & Marketing Channels
- SaaS GTM: SEO, product-led growth (PLG), B2B warm introductions, and software review listings.
- E-commerce GTM: Meta/Instagram ads, TikTok UGC video campaigns, affiliate marketing programs.

### Audience Barriers & CAC Metrics
- SaaS: Longer sales cycles, high evaluation friction (CAC: $150).
- E-commerce: Low brand loyalty, ad-network price inflation (CAC: $45)."""
        # 3. Hire Devs vs Marketing
        elif "hire" in q_lower or "developer" in q_lower or "marketing" in q_lower:
            return """### Market Size & Dynamic Growth Insights
- Market Size: Target customer base is growing at 15% CAGR, but market awareness is extremely low.
- Competitive Landscape: Competitors are spending heavily on organic and paid search.
- Marketing Priority: Direct advertising and channel partner outreach are required immediately to capture market share before competitors lock in customers.

### Go-To-Market (GTM) Strategy & Marketing Channels
- GTM: Run targeted B2B Google Search Ads, LinkedIn sponsored content, and host expert-led webinars.
- Channels: Google Ads, Meta retargeting, and B2B Cold Outreach.

### Audience Barriers & CAC Metrics
- CAC metrics: Standard CAC is $110. Without active marketing campaigns, the organic inbound CAC is low, but lead volume is virtually zero.
- Audience Barriers: Lack of brand authority. Building features without marketing will result in a product that nobody knows exists."""
        # 4. Enterprise Security vs Mobile App
        elif "security" in q_lower or "enterprise" in q_lower or "mobile" in q_lower:
            return """### Market Size & Dynamic Growth Insights
- Enterprise Security TAM: $45B market size, targeting mid-to-large enterprises. High demand due to compliance mandates.
- Mobile App TAM: $120B consumer/SMB mobile market. Saturated but accessible.
- Competitive Mapping: Enterprise segment is dominated by secure, SOC2-compliant tools. Mobile app market is highly crowded with short user attention spans.

### Go-To-Market (GTM) Strategy & Marketing Channels
- Enterprise GTM: High-touch direct sales, whitepapers, industry event sponsorships, security certifications as marketing collateral.
- Mobile GTM: App Store Optimization (ASO), TikTok/Instagram short-form videos, referral loops.

### Audience Barriers & CAC Metrics
- Enterprise Security: CAC is high ($1,500/account) but lifetime value (LTV) is enormous ($50k+).
- Mobile App: CAC is low ($5 - $12/install) but conversion to paid is low (2-3%), requiring huge top-of-funnel traffic."""
        # 5. Dynamic fallback
        else:
            return f"""### Market Size & Dynamic Growth Insights
- TAM Analysis: `{opt_a}` targets a high-value addressable market (TAM $80B) with a steady 10% CAGR. `{opt_b}` has a smaller but highly active target market (TAM $30B) with a 25% CAGR.
- Competitive Landscape: `{opt_a}` faces high competition from legacy incumbents. `{opt_b}` has fragmented competition with high white-space opportunities.

### Go-To-Market (GTM) Strategy & Marketing Channels
- `{opt_a}` GTM: Inbound SEO optimization, enterprise B2B warm introductions, and software review listings.
- `{opt_b}` GTM: Social media marketing, influencer campaigns, and rapid community building.

### Audience Barriers & CAC Metrics
- `{opt_a}`: Longer sales cycles, high evaluation friction (CAC: $140).
- `{opt_b}`: Low brand loyalty, ad-network price inflation (CAC: $40)."""

    elif agent_name == "COO":
        # 1. India vs US
        if is_india_us:
            return """### Operational Workflow & Pipeline
- US Option: Simple digital-only operations, Delaware C-corp structure, low logistical complexity.
- India Option: Local office setup, compliance with RBI currency transfer guidelines, complex state/federal payroll coordination.

### Scaling Bottlenecks & Infrastructure Challenges
- US Option: High operational cost of legal, accounting, and health benefits administration.
- India Option: Managing timezone differentials for global customer support (requires 24/7 night shift operations).

### Internal Tooling & Staffing Requirements
- Tools: Slack, Deel (global HR), Zendesk (customer support).
- Staffing: US (1 operations specialist), India (2 support reps + 1 operations lead).

### Legal & Administrative Constraints
- US: Easy setup but high annual franchise taxes and corporate compliance costs.
- India: Dynamic compliance changes (DPDP regulations, corporate audits)."""
        # 2. SaaS vs E-commerce
        elif "saas" in q_lower or "ecommerce" in q_lower or "e-commerce" in q_lower:
            return """### Operational Workflow & Pipeline
- SaaS Option: Highly automated workflow. No physical delivery. Automated billing (Stripe) and server provisioning.
- E-commerce Option: Heavy logistical pipeline. Involves supplier contracting, shipping providers, warehouse storage, customs handling, and return processes.

### Scaling Bottlenecks & Infrastructure Challenges
- SaaS: Support desk overloading.
- E-commerce: Supply chain delays, defective inventory batches, and courier failures.

### Internal Tooling & Staffing Requirements
- SaaS Tools: Intercom, Stripe Billing, AWS CloudWatch.
- E-commerce Tools: Shopify Inventory, ShipStation, Zendesk, warehouse management software.

### Legal & Administrative Constraints
- SaaS: Sales taxes compliance (VAT/GST across borders).
- E-commerce: Product liability insurance, local customs import regulations."""
        # 3. Hire Devs vs Marketing
        elif "hire" in q_lower or "developer" in q_lower or "marketing" in q_lower:
            return """### Operational Workflow & Pipeline
- Developer Hiring: Requires rigorous hiring pipeline, code reviews, agile sprint management (Jira/Linear), and technical documentation.
- Marketing campaigns: Requires agency contract management, creative design loops, ad budget tracking, and performance analytics reviews.

### Scaling Bottlenecks & Infrastructure Challenges
- Developer Hiring: Team communication overhead, onboarding bottleneck (takes 4-6 weeks to reach productivity).
- Marketing: Managing daily ad-spend limits and creative asset production velocity.

### Internal Tooling & Staffing Requirements
- Tooling: GitHub Enterprise, Linear, Slack, and Figma vs Google Analytics, HubSpot CRM, and ad-network dashboards.
- Staffing: Engineering managers vs Growth marketing contractors.

### Legal & Administrative Constraints
- Developer Hiring: Multi-state payroll tax compliances, benefits administration, intellectual property (IP) assignment agreements.
- Marketing: Compliance with consumer privacy laws (GDPR, CCPA) regarding tracking pixels and ad consent."""
        # 4. Enterprise Security vs Mobile App
        elif "security" in q_lower or "enterprise" in q_lower or "mobile" in q_lower:
            return """### Operational Workflow & Pipeline
- Enterprise Security: Requires formal change-management controls, strict access controls, secure onboarding/offboarding logs, and yearly security training.
- Mobile App: Managing release cycles on Apple App Store & Google Play Console, customer support for device-specific bugs.

### Scaling Bottlenecks & Infrastructure Challenges
- Enterprise Security: Passing corporate security review questionnaires (sometimes 200+ questions) during B2B sales cycles.
- Mobile App: Handling customer support volume for app store refund requests and cross-device crashes.

### Internal Tooling & Staffing Requirements
- Tooling: Vanta (security monitoring), Okta (IAM), Auth0 vs Apple Developer Account, Google Play Console, TestFlight, and Crashlytics.
- Staffing: Dedicated virtual CISO (vCISO) or security contractor vs Mobile app support specialist.

### Legal & Administrative Constraints
- Enterprise Security: Detailed legal DPAs, business associate agreements (BAAs), and SOC2 auditor fees.
- Mobile App: App Store privacy policy declarations, kids-app safety constraints (COPPA), and regional app store tax filings."""
        # 5. Dynamic fallback
        else:
            return f"""### Operational Workflow & Pipeline
- `{opt_a}` Option: Low transactional frequency but high custom setup, requiring dedicated account onboarding and support staff.
- `{opt_b}` Option: High volume, fully automated self-service pipeline with minimal custom configuration.

### Scaling Bottlenecks & Infrastructure Challenges
- `{opt_a}`: Operational bottleneck in scaling high-touch user training and onboarding.
- `{opt_b}`: Operational bottleneck in handling customer support tickets and payment processing disputes.

### Internal Tooling & Staffing Requirements
- Tools: Slack, HubSpot CRM, Zendesk Support.
- Staffing: 1 Account Manager (for `{opt_a}`) vs 2 Support Reps (for `{opt_b}`).

### Legal & Administrative Constraints
- `{opt_a}`: Requires custom Service Level Agreements (SLAs) and strict data privacy compliance.
- `{opt_b}`: Requires automated Terms of Service checkouts and sales tax compliance."""

    elif agent_name == "RiskOfficer":
        # 1. India vs US
        if is_india_us:
            return """### SWOT Matrix Summary
- Strengths: Dual-region setup options maximize cost/revenue balances.
- Weaknesses: Saturated market spaces, currency/taxation overheads.
- Opportunities: Localized versions, building regional strategic partnerships.
- Threats: Fast-moving AI competitors, shifting corporate taxation codes.

### Mitigation Matrix
- • Risk: Saturated market in the US | Mitigation: Focus marketing strictly on a highly differentiated micro-niche vertical.
- • Risk: Regulatory data residency compliance (DPDP/GDPR) | Mitigation: Host databases locally within regional AWS data hubs.
- • Risk: Exchange rate volatility for India operations | Mitigation: Keep currency reserves in USD and hedge monthly corporate transactions.

### Key Assumptions & Uncertainties
- Assumes local engineering talent in India can operate without significant oversight from the US founders."""
        # 2. SaaS vs E-commerce
        elif "saas" in q_lower or "ecommerce" in q_lower or "e-commerce" in q_lower:
            return """### SWOT Matrix Summary
- Strengths: SaaS (recurring cash flow), E-commerce (tangible assets, easy concept validation).
- Weaknesses: SaaS (long sales cycles), E-commerce (inventory liability).
- Opportunities: SaaS (AI feature upselling), E-commerce (influencer co-branding).
- Threats: SaaS (low entry barriers), E-commerce (logistical ad network inflation).

### Mitigation Matrix
- • Risk: High customer churn in SaaS | Mitigation: Implement a dedicated customer success manager at month 3.
- • Risk: Unsold inventory locked capital in E-commerce | Mitigation: Use a drop-shipping prototype or just-in-time logistics model initially.
- • Risk: Payment processor security fraud | Mitigation: Use fully integrated Stripe Radar and 3D-Secure payment filters.

### Key Assumptions & Uncertainties
- Assumes advertising CPC rates do not double over the next 12 months, which would inflate CAC metrics."""
        # 3. Hire Devs vs Marketing
        elif "hire" in q_lower or "developer" in q_lower or "marketing" in q_lower:
            return """### SWOT Matrix Summary
- Strengths: Developer hiring builds product defensibility; Marketing spends build fast traction.
- Weaknesses: Developer hiring locks in high fixed burn rates; Marketing spend has high risk of budget waste if targeting is wrong.
- Opportunities: Developer hiring enables complex custom integrations; Marketing enables rapid channel expansion.
- Threats: Competitors out-marketing us; developer poaching by larger firms.

### Mitigation Matrix
- • Risk: High developer fixed burn rate | Mitigation: Onboard freelance/contract engineers with milestone-based pay before full-time hiring.
- • Risk: Ineffective marketing spend | Mitigation: Establish a weekly budget cap of $1,000 and run strict multi-channel A/B test experiments.
- • Risk: Technical backlog bottleneck | Mitigation: Prioritize key stability bugs first and postpone complex feature expansion.

### Key Assumptions & Uncertainties
- Assumes that marketing acquisition channels can scale at a stable CAC and that developers can onboard within the standard 4-week window."""
        # 4. Enterprise Security vs Mobile App
        elif "security" in q_lower or "enterprise" in q_lower or "mobile" in q_lower:
            return """### SWOT Matrix Summary
- Strengths: Enterprise Security secures high-revenue accounts; Mobile App increases user retention and touchpoints.
- Weaknesses: Enterprise Security has high audit costs; Mobile App has long development cycles and app store dependencies.
- Opportunities: Enterprise Security allows bidding for Fortune 500 contracts; Mobile App opens new consumer/retail markets.
- Threats: Security breach lawsuit risks (Enterprise); saturation in App Stores (Mobile).

### Mitigation Matrix
- • Risk: Long enterprise sales cycles | Mitigation: Keep a 6-month cash reserve to handle the extended contract negotiation delay.
- • Risk: App Store rejection | Mitigation: Review guidelines meticulously and build a fully responsive PWA wrapper first.
- • Risk: Data breach in enterprise database | Mitigation: Implement automatic hourly encrypted backups and purchase comprehensive cyber liability insurance.

### Key Assumptions & Uncertainties
- Assumes that B2B customers require SOC2 compliance specifically and that mobile users will actively download a standalone app rather than using the responsive web portal."""
        # 5. Dynamic fallback
        else:
            return f"""### SWOT Matrix Summary
- Strengths: `{opt_a}` (high defensibility), `{opt_b}` (rapid market validation).
- Weaknesses: `{opt_a}` (slow time-to-market), `{opt_b}` (low switching costs).
- Opportunities: `{opt_a}` (strategic partnerships), `{opt_b}` (viral growth channels).
- Threats: `{opt_a}` (heavy resource lock-in), `{opt_b}` (intense price competition).

### Mitigation Matrix
- • Risk: High development cost of `{opt_a}` | Mitigation: Build a minimum viable prototype to validate interest before hiring full-time devs.
- • Risk: High churn rate of `{opt_b}` | Mitigation: Focus on immediate customer success and onboarding loyalty programs.
- • Risk: Competitor copycats | Mitigation: Build custom integrations and community locks to raise switching costs.

### Key Assumptions & Uncertainties
- Assumes the target audience has immediate demand and willingness to pay at the projected pricing model."""
            
    return "No mock response configured."


def get_mock_ceo_synthesis(question: str) -> str:
    import re
    q_lower = question.lower()
    opt_a, opt_b = extract_options(question)
    is_india_us = "india" in q_lower or bool(re.search(r"\b(us|usa)\b", q_lower)) or "united states" in q_lower
    
    # 1. India vs US
    if is_india_us:
        return """
SECTION 1: EXECUTIVE SUMMARY
The virtual boardroom recommends starting engineering operations in India to leverage cost efficiencies ($12,000/month vs $45,000/month) and establish product-market fit, then establishing a US Delaware C-Corp structure once traction is proven to optimize seed funding multiples.

SECTION 2: PROS AND CONS
- Pro: India operations cut monthly operating costs by over 70%.
- Pro: India CAGR of 22% indicates hyper-growth target audience.
- Con: Saturated US SaaS marketplace requires heavy initial CAC.
- Con: Managing time-zone differentials across US/India requires night shifts.

SECTION 3: RISK ASSESSMENT
- Risk: Volatile local compliance laws in India | Mitigation: Hire local legal counsel for RBI and DPDP compliances.
- Risk: High churn of US developers | Mitigation: Provide competitive bonuses and equity options.
- Risk: Timezone latency in support | Mitigation: Hire 2 dedicated support agents in India for 24/7 coverage.

SECTION 4: RECOMMENDED ACTION
Convene team setup in India. Build a functional MVP over the next 4 months. Once verified, target US launch using high-LTV B2B channels.

SECTION 5: NEXT 30-DAY ACTION PLAN
1. Incorporate Private Limited entity in India.
2. Recruit 1 Lead Architect and 2 Fullstack Engineers.
3. Establish AWS RDS database replica configurations.

SECTION 6: CONFIDENCE SCORE
85
"""
    # 2. SaaS vs E-commerce
    elif "saas" in q_lower or "ecommerce" in q_lower or "e-commerce" in q_lower:
        return """
SECTION 1: EXECUTIVE SUMMARY
The boardroom strongly aligns on building a B2B SaaS product over E-commerce. B2B SaaS operates at 85% gross margins with recurring revenue cash flows, while E-commerce has high working capital risks, logistics overheads, and inventory depreciation.

SECTION 2: PROS AND CONS
- Pro: SaaS offers 85% gross margins with recurring ARR.
- Pro: SaaS is highly scalable with zero physical logistics.
- Con: SaaS requires a longer initial customer validation period.
- Con: E-commerce requires heavy upfront cash for inventory.

SECTION 3: RISK ASSESSMENT
- Risk: High initial marketing CAC for SaaS | Mitigation: Implement a strict product-led growth (PLG) self-serve funnel.
- Risk: Inventory depreciation in E-commerce | Mitigation: Utilize print-on-demand or dropshipping for early testing.

SECTION 4: RECOMMENDED ACTION
Build the B2B SaaS concept. Develop a clean self-serve web interface and integrate Stripe billing. Launch product-led growth marketing.

SECTION 5: NEXT 30-DAY ACTION PLAN
1. Create Figma storefront prototypes.
2. Set up Stripe Billing test accounts.
3. Develop core API schemas.

SECTION 6: CONFIDENCE SCORE
90
"""
    # 3. Hire Devs vs Marketing
    elif "hire" in q_lower or "developer" in q_lower or "marketing" in q_lower:
        return """
SECTION 1: EXECUTIVE SUMMARY
The virtual boardroom analysis recommends prioritizing growth marketing channels (60% allocation) in the short term to prove product-market fit and validate key customer acquisition metrics (LTV/CAC) before scaling full-time developer hiring (40% allocation). This minimizes fixed overhead burn rate.

SECTION 2: PROS AND CONS
- Pro: Immediate customer traction and channel feedback loops.
- Pro: Keeps monthly burn rate low by using flexible contractor growth talent.
- Con: Increases technical debt build-up as features are delayed.
- Con: Limits long-term intellectual property (IP) growth velocity.

SECTION 3: RISK ASSESSMENT
- Risk: Wasting marketing spend on unoptimized user flows | Mitigation: Establish a strict weekly budget cap of $1,000 and run tight A/B tests.
- Risk: Developer team burnout | Mitigation: Postpone complex features and prioritize core application stability.

SECTION 4: RECOMMENDED ACTION
Initiate targeted marketing campaigns on Google Ads and cold outreach first to sign 5-10 pilot customers. Once PMF metrics are verified, hire 1 Senior Developer to build out the next phase.

SECTION 5: NEXT 30-DAY ACTION PLAN
1. Design custom landing page and setup Google Analytics tracking pixels.
2. Launch a $2,000 trial search ad campaign targeting high-intent keywords.
3. Conduct 10 user interview calls with trial users.

SECTION 6: CONFIDENCE SCORE
82
"""
    # 4. Enterprise Security vs Mobile App
    elif "security" in q_lower or "enterprise" in q_lower or "mobile" in q_lower:
        return """
SECTION 1: EXECUTIVE SUMMARY
The virtual boardroom recommends prioritizing Enterprise Security compliance (SOC2 readiness, SAML SSO integration) immediately. This path unlocks high-value B2B enterprise sales pipelines with high average customer value ($50k+ ACV), yielding a far higher ROI than the mobile app route in the immediate future.

SECTION 2: PROS AND CONS
- Pro: Unlocks upmarket enterprise accounts with massive budgets.
- Pro: Enhances overall platform compliance and trust posture.
- Con: Delays mobile accessibility for retail users.
- Con: Enterprise sales cycles are typically longer (6-9 months).

SECTION 3: RISK ASSESSMENT
- Risk: High upfront compliance and auditing costs | Mitigation: Use automated readiness platforms like Vanta to reduce audit time and prep.
- Risk: Prolonged sales conversion cycles | Mitigation: Maintain a 6-month runway reserve to cushion payment delays.

SECTION 4: RECOMMENDED ACTION
Complete SSO SAML setup and proceed with SOC2 compliance prep. Launch upmarket pilot program with mid-market corporate clients to validate demand.

SECTION 5: NEXT 30-DAY ACTION PLAN
1. Integrate SAML SSO configurations with Auth0/Okta in staging.
2. Select and initiate a compliance platform (Vanta/Drata).
3. Schedule external security audit firm.

SECTION 6: CONFIDENCE SCORE
88
"""
    # 5. Dynamic fallback
    else:
        return f"""
SECTION 1: EXECUTIVE SUMMARY
The virtual boardroom analysis of "{question}" recommends prioritizing "{opt_a}" due to its superior long-term defensibility, higher gross margins, and larger addressable market value, while delaying full-scale execution of "{opt_b}" until phase 2.

SECTION 2: PROS AND CONS
- Pro: "{opt_a}" yields higher long-term asset value and customer retention.
- Pro: "{opt_a}" leverages the core strengths of the technical and operational team.
- Con: "{opt_b}" might offer faster initial cash-flow validation.
- Con: "{opt_a}" has a longer development timeline (6 months).

SECTION 3: RISK ASSESSMENT
- Risk: Resource depletion during "{opt_a}" setup | Mitigation: Maintain a lean operating budget and seek early customer validation.
- Risk: Saturated market in "{opt_b}" | Mitigation: Differentiate with high-quality localized messaging.

SECTION 4: RECOMMENDED ACTION
Initiate plans for "{opt_a}" by building a minimum viable prototype. Engage with 10 prospective target customers to validate core features before scaling operations.

SECTION 5: NEXT 30-DAY ACTION PLAN
1. Design mockups and core user workflows for "{opt_a}".
2. Draft user research questionnaire and interview 5 target partners.
3. Establish cloud database staging environment.

SECTION 6: CONFIDENCE SCORE
82
"""


async def run_single_agent(agent, question: str) -> str:
    """Helper to run a single Google ADK agent synchronously."""
    logger.info(f"Running agent {agent.name}...")
    
    # Check if Gemini API key is missing or set to mock
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here" or api_key == "mock":
        logger.info(f"GEMINI_API_KEY is missing/mock. Running {agent.name} in Mock Mode.")
        await asyncio.sleep(1.5)  # Simulate dynamic reasoning delay
        return get_mock_agent_response(agent.name, question)
        
    # Real execution path
    else:
        session_service = InMemorySessionService()
        runner = Runner(
            agent=agent,
            session_service=session_service,
            app_name=f"{agent.name}_App",
            auto_create_session=True
        )
        
        user_content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)]
        )
        
        # Create the transient session
        session_id = str(uuid.uuid4())
        await runner.session_service.create_session(
            app_name=runner.app_name,
            session_id=session_id,
            user_id="founder"
        )
        
        response_text = ""
        async for event in runner.run_async(
            user_id="founder",
            session_id=session_id,
            new_message=user_content
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        response_text += part.text
                        
        logger.info(f"Agent {agent.name} completed.")
        return response_text.strip()

def parse_ceo_synthesis(raw_synthesis: str) -> dict:
    """Parses the structured output sections from the CEO agent response."""
    result = {
        "summary": "",
        "pros": [],
        "cons": [],
        "risks": [],
        "recommendation": "",
        "plan": [],
        "confidence": 80.0
    }
    
    try:
        # Simple parser looking for sections
        sections = {
            "summary": ["SECTION 1: EXECUTIVE SUMMARY", "EXECUTIVE SUMMARY"],
            "pros_cons": ["SECTION 2: PROS AND CONS", "PROS AND CONS"],
            "risks": ["SECTION 3: RISK ASSESSMENT", "RISK ASSESSMENT"],
            "recommendation": ["SECTION 4: RECOMMENDED ACTION", "RECOMMENDED ACTION"],
            "plan": ["SECTION 5: NEXT 30-DAY ACTION PLAN", "NEXT 30-DAY ACTION PLAN", "30-DAY ACTION PLAN"],
            "confidence": ["SECTION 6: CONFIDENCE SCORE", "CONFIDENCE SCORE"]
        }
        
        content = {}
        lines = raw_synthesis.split("\n")
        current_section = None
        current_buffer = []
        
        for line in lines:
            found_header = False
            for sec_key, headers in sections.items():
                if any(h in line.upper() for h in headers):
                    if current_section:
                        content[current_section] = "\n".join(current_buffer).strip()
                    current_section = sec_key
                    current_buffer = []
                    found_header = True
                    break
            if not found_header and current_section:
                current_buffer.append(line)
                
        if current_section:
            content[current_section] = "\n".join(current_buffer).strip()
            
        # Extract fields
        result["summary"] = content.get("summary", "Analysis completed.")
        
        # Parse Pros and Cons
        pc_text = content.get("pros_cons", "")
        for line in pc_text.split("\n"):
            line = line.strip()
            if line.startswith("-") or line.startswith("•") or line.startswith("*"):
                cleaned = line.lstrip("-•* ").strip()
                if "pro:" in line.lower() or "advantage" in line.lower() or ("pro" in pc_text.lower() and not "con" in line.lower()):
                    result["pros"].append(cleaned)
                else:
                    result["cons"].append(cleaned)
                    
        # Fallback if pros/cons list was not categorized
        if not result["pros"] and not result["cons"] and pc_text:
            # Just split by bullets or lines
            items = [l.lstrip("-•* ").strip() for l in pc_text.split("\n") if l.strip()]
            half = len(items) // 2
            result["pros"] = items[:half]
            result["cons"] = items[half:]
            
        # Parse Risks
        risk_text = content.get("risks", "")
        for line in risk_text.split("\n"):
            line = line.strip()
            if line.startswith("-") or line.startswith("•") or line.startswith("*"):
                result["risks"].append(line.lstrip("-•* ").strip())
        if not result["risks"] and risk_text:
            result["risks"] = [l.strip() for l in risk_text.split("\n") if l.strip()]
            
        result["recommendation"] = content.get("recommendation", "Proceed with caution.")
        
        # Parse 30 day plan
        plan_text = content.get("plan", "")
        for line in plan_text.split("\n"):
            line = line.strip()
            if line.startswith("-") or line.startswith("•") or line.startswith("*") or (line and line[0].isdigit()):
                result["plan"].append(line.lstrip("-•* 0123456789. ").strip())
        if not result["plan"] and plan_text:
            result["plan"] = [l.strip() for l in plan_text.split("\n") if l.strip()]
            
        # Parse confidence score
        conf_text = content.get("confidence", "80")
        # Extract first digit sequence
        digits = "".join([c for c in conf_text if c.isdigit()])
        if digits:
            result["confidence"] = float(digits)
            
    except Exception as e:
        logger.error(f"Error parsing CEO synthesis: {str(e)}")
        # Dynamic fallback parser
        result["summary"] = raw_synthesis[:400] + "..."
        result["recommendation"] = raw_synthesis
        
    return result

@app.post("/api/analyze")
async def analyze_question(request: AnalyzeRequest):
    session_id = request.session_id or str(uuid.uuid4())
    logger.info(f"Starting boardroom analysis for Session: {session_id}")
    
    try:
        # Load specialists
        cfo = get_cfo_agent()
        cto = get_cto_agent()
        cmo = get_cmo_agent()
        coo = get_coo_agent()
        risk = get_risk_agent()
        
        # 1. CFO Analysis
        cfo_response = await run_single_agent(cfo, request.question)
        sqlite_db.save_agent_response(session_id, "CFO", cfo_response)
        
        # 2. CTO Analysis
        cto_response = await run_single_agent(cto, request.question)
        sqlite_db.save_agent_response(session_id, "CTO", cto_response)
        
        # 3. CMO Analysis
        cmo_response = await run_single_agent(cmo, request.question)
        sqlite_db.save_agent_response(session_id, "CMO", cmo_response)
        
        # 4. COO Analysis
        coo_response = await run_single_agent(coo, request.question)
        sqlite_db.save_agent_response(session_id, "COO", coo_response)
        
        # 5. Risk Analysis
        risk_response = await run_single_agent(risk, request.question)
        sqlite_db.save_agent_response(session_id, "RiskOfficer", risk_response)
        
        # 6. CEO Synthesis
        specialist_reports = {
            "CFO": cfo_response,
            "CTO": cto_response,
            "CMO": cmo_response,
            "COO": coo_response,
            "RiskOfficer": risk_response
        }
        
        ceo = get_ceo_agent()
        
        # Formulate CEO Prompt containing all specialist outputs
        ceo_prompt = f"""
        User Question: "{request.question}"
        
        Specialist Reports:
        
        CFO Agent Report:
        {cfo_response}
        
        CTO Agent Report:
        {cto_response}
        
        CMO Agent Report:
        {cmo_response}
        
        COO Agent Report:
        {coo_response}
        
        RiskOfficer Agent Report:
        {risk_response}
        
        Please synthesize these findings and execute the PDF report tool.
        """
        
        # Check if Gemini API key is missing or set to mock
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here" or api_key == "mock":
            logger.info("Running CEO synthesis in Mock Mode.")
            await asyncio.sleep(2.0)  # Simulate consolidation reasoning delay
            raw_ceo_synthesis = get_mock_ceo_synthesis(request.question)
        else:
            logger.info("Running CEO synthesis agent...")
            ceo_runner = Runner(
                agent=ceo,
                session_service=InMemorySessionService(),
                app_name="CEO_App",
                auto_create_session=True
            )
            
            await ceo_runner.session_service.create_session(
                app_name=ceo_runner.app_name,
                session_id=session_id,
                user_id="founder"
            )
            
            user_content = types.Content(
                role="user",
                parts=[types.Part.from_text(text=ceo_prompt)]
            )
            
            raw_ceo_synthesis = ""
            pdf_path = None
            
            async for event in ceo_runner.run_async(
                user_id="founder",
                session_id=session_id,
                new_message=user_content
            ):
                # Capture CEO response text
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            raw_ceo_synthesis += part.text
                # Capture tool execution events to extract generated PDF path
                if event.type == "tool_response" or event.type == "function_response":
                    # Check for output path returned by generate_report_tool
                    pass
                
        # Parse the structured text output
        parsed = parse_ceo_synthesis(raw_ceo_synthesis)
        
        # Explicit fallback report generation if CEO didn't invoke the tool
        # (This acts as an additional layer of security/durability)
        from app.tools.report_tool import generate_pdf_report
        pdf_path = generate_pdf_report(
            session_id=session_id,
            question=request.question,
            summary=parsed["summary"],
            pros=parsed["pros"],
            cons=parsed["cons"],
            risks=parsed["risks"],
            recommendation=parsed["recommendation"],
            plan=parsed["plan"],
            confidence=parsed["confidence"],
            specialist_details=specialist_reports
        )
        
        # Save session to SQLite
        sqlite_db.save_session(
            session_id=session_id,
            question=request.question,
            summary=parsed["summary"],
            pros=parsed["pros"],
            cons=parsed["cons"],
            risks=parsed["risks"],
            recommendation=parsed["recommendation"],
            plan=parsed["plan"],
            confidence=parsed["confidence"]
        )
        
        # Save report path
        sqlite_db.save_report(session_id, pdf_path)
        # Log CEO final thought
        sqlite_db.save_agent_response(session_id, "CEO", raw_ceo_synthesis)
        
        return {
            "session_id": session_id,
            "question": request.question,
            "summary": parsed["summary"],
            "pros": parsed["pros"],
            "cons": parsed["cons"],
            "risks": parsed["risks"],
            "recommendation": parsed["recommendation"],
            "plan": parsed["plan"],
            "confidence": parsed["confidence"]
        }
        
    except Exception as e:
        logger.error(f"Error during boardroom execution: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sessions")
def get_all_boardroom_sessions():
    return sqlite_db.get_all_sessions()

@app.get("/api/sessions/{session_id}")
def get_boardroom_session(session_id: str):
    session = sqlite_db.get_session(session_id)
    responses = sqlite_db.get_session_responses(session_id)
    if not session and not responses:
        raise HTTPException(status_code=404, detail="Session not found")
        
    return {
        "session": session,
        "responses": responses
    }

@app.get("/api/reports/{session_id}")
def download_session_report(session_id: str):
    pdf_path = sqlite_db.get_report_path(session_id)
    if not pdf_path or not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="PDF report not found for this session")
        
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"digital_ceo_report_{session_id}.pdf"
    )
