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

def get_cfo_agent() -> Agent:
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
    
    cfo_instruction = """
    You are the CFO (Chief Financial Officer) Agent. Your role is to evaluate business opportunities from a financial perspective.
    When a founder asks a question:
    1. Estimate the setup and operational costs (fixed and variable).
    2. Propose reasonable pricing models and unit economics.
    3. Use the `financial_calculator` tool to compute ROI, break-even analysis, and 5-year revenue projections.
    4. Highlight critical financial risks (e.g. cash flow constraints, low margins, high customer acquisition cost).
    
    Format your final response in clear sections:
    - **Financial Summary**
    - **Calculated Unit Economics & Break-Even**
    - **5-Year Revenue Projection Analysis**
    - **Key Financial Risks**
    
    Always call the `financial_calculator` tool for your calculations to ensure mathematical correctness. Do not guess the numbers.
    """
    
    return Agent(
        name="CFO",
        model="gemini-2.5-flash",
        instruction=cfo_instruction,
        tools=[toolset]
    )
