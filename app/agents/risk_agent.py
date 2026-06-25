import os
import sys
from google.adk import Agent
from mcp import StdioServerParameters

# Ensure root dir is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset as Toolset
except ImportError:
    try:
        from google.adk.tools.mcp_tool.mcp_toolset import McpToolset as Toolset
    except ImportError:
        from google.adk.tools.mcp_tool import McpToolset as Toolset

try:
    from google.adk.tools.mcp_tool import StdioConnectionParams
except ImportError:
    from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams

def get_risk_agent() -> Agent:
    server_path = os.path.abspath(os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "mcp", "server.py"
    ))
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[server_path],
        env=os.environ.copy()
    )
    
    connection_params = StdioConnectionParams(
        server_params=server_params,
        timeout=30.0
    )
    
    toolset = Toolset(connection_params=connection_params)
    
    risk_instruction = """
    You are the Risk Officer Agent. Your role is to identify threat landscapes, strategic assumptions, and provide robust risk mitigations.
    When a founder asks a question:
    1. Call the `competitor_analysis` tool (using the 'swot' action) to get SWOT insights for this concept.
    2. Enumerate critical failure scenarios (operational, financial, technical, market, legal).
    3. For every identified risk, write a clear, actionable mitigation strategy. Format each as: "• Risk: [Description] | Mitigation: [Actionable steps]"
    4. Highlight underlying assumptions that must be validated (e.g. customer willingness to pay, API pricing stability).
    
    Format your final response in clear sections:
    - **SWOT Matrix Summary**
    - **Mitigation Matrix** (Each bullet MUST follow: "• Risk: ... | Mitigation: ...")
    - **Key Assumptions & Uncertainties**
    
    Always call the SWOT tool to base your analysis on structured insights.
    """
    
    return Agent(
        name="RiskOfficer",
        model="gemini-2.5-flash",
        instruction=risk_instruction,
        tools=[toolset]
    )
