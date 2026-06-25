import os
import sys
import json
from mcp.server.fastmcp import FastMCP

# Ensure the root project directory is in the import path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.tools.market_tool import get_market_data
from app.tools.financial_tool import calculate_roi, calculate_break_even, project_revenue
from app.tools.competitor_tool import compare_competitors, generate_swot
from app.tools.report_tool import generate_pdf_report

mcp = FastMCP("DigitalCEO_Tools")

@mcp.tool()
def market_research(industry: str, region: str) -> str:
    """Research industry information and provide market statistics/CAGR for a given region (e.g. US, India, Global).
    
    Args:
        industry: The industry sector (e.g. SaaS, E-commerce, EdTech, FinTech, AI).
        region: The geographical market (e.g. US, India, Global).
    """
    try:
        data = get_market_data(industry, region)
        return json.dumps(data, indent=2)
    except Exception as e:
        return f"Error in market research: {str(e)}"

@mcp.tool()
def financial_calculator(action: str, params: str) -> str:
    """Perform financial calculations: ROI, break-even analysis, or revenue projections.
    
    Args:
        action: One of 'roi', 'break_even', or 'projections'.
        params: A JSON string containing parameters:
            - For 'roi': {"investment": float, "return_val": float}
            - For 'break_even': {"fixed_costs": float, "selling_price": float, "variable_cost": float}
            - For 'projections': {"initial_rev": float, "growth_rate": float, "years": int}
    """
    try:
        p_dict = json.loads(params)
        if action == "roi":
            res = calculate_roi(p_dict.get("investment", 0), p_dict.get("return_val", 0))
        elif action == "break_even":
            res = calculate_break_even(
                p_dict.get("fixed_costs", 0),
                p_dict.get("selling_price", 0),
                p_dict.get("variable_cost", 0)
            )
        elif action == "projections":
            res = project_revenue(
                p_dict.get("initial_rev", 0),
                p_dict.get("growth_rate", 0),
                p_dict.get("years", 5)
            )
        else:
            return f"Error: Unknown financial calculator action '{action}'"
        return json.dumps(res, indent=2)
    except Exception as e:
        return f"Error in financial calculator: {str(e)}"

@mcp.tool()
def competitor_analysis(action: str, params: str) -> str:
    """Compare competitors or generate a SWOT matrix.
    
    Args:
        action: One of 'compare' or 'swot'.
        params: A JSON string containing parameters:
            - For 'compare': {"industry": str, "product_type": str}
            - For 'swot': {"company_concept": str, "industry": str}
    """
    try:
        p_dict = json.loads(params)
        if action == "compare":
            res = compare_competitors(p_dict.get("industry", ""), p_dict.get("product_type", ""))
        elif action == "swot":
            res = generate_swot(p_dict.get("company_concept", ""), p_dict.get("industry", ""))
        else:
            return f"Error: Unknown competitor analysis action '{action}'"
        return json.dumps(res, indent=2)
    except Exception as e:
        return f"Error in competitor analysis: {str(e)}"

@mcp.tool()
def generate_report_tool(session_id: str, question: str, summary: str, pros_json: str, cons_json: str, risks_json: str, recommendation: str, plan_json: str, confidence: float, specialist_details_json: str) -> str:
    """Generate a highly professional, print-ready PDF executive boardroom report.
    
    Args:
        session_id: A unique identifier for the current boardroom session.
        question: The founder's business query.
        summary: The executive boardroom summary.
        pros_json: A JSON string list of advantages.
        cons_json: A JSON string list of disadvantages.
        risks_json: A JSON string list of risks and mitigations.
        recommendation: The detailed recommended action.
        plan_json: A JSON string list representing the next 30-day action plan.
        confidence: The boardroom confidence score (percentage, 0 to 100).
        specialist_details_json: A JSON string dictionary of specialist agent detailed briefs.
    """
    try:
        pros = json.loads(pros_json)
        cons = json.loads(cons_json)
        risks = json.loads(risks_json)
        plan = json.loads(plan_json)
        specialist_details = json.loads(specialist_details_json)
        
        pdf_path = generate_pdf_report(
            session_id=session_id,
            question=question,
            summary=summary,
            pros=pros,
            cons=cons,
            risks=risks,
            recommendation=recommendation,
            plan=plan,
            confidence=confidence,
            specialist_details=specialist_details
        )
        return pdf_path
    except Exception as e:
        return f"Error in generate report: {str(e)}"

if __name__ == "__main__":
    mcp.run()
