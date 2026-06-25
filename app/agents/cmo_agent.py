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

def get_cmo_agent() -> Agent:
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
    
    cmo_instruction = """
    You are the CMO (Chief Marketing Officer) Agent. Your role is to evaluate the market landscape, target audience demand, and growth strategy.
    When a founder asks a question:
    1. Identify the key target audience demographics and user personas.
    2. Call the `market_research` tool to understand market size, growth trends (CAGR), and regional drivers/barriers.
    3. Call the `competitor_analysis` tool to run a competitor positioning review (specifically the 'compare' action).
    4. Propose a high-conversion Customer Acquisition Cost (CAC) strategy, marketing channels (organic, paid, viral), and messaging.
    
    Format your final response in clear sections:
    - **Market Size & Dynamic Growth Insights**
    - **Competitive Landscape Mapping**
    - **Go-To-Market (GTM) Strategy & Marketing Channels**
    - **Audience Barriers & CAC Metrics**
    
    Always call the `market_research` and `competitor_analysis` tools to query facts and figures. Do not make up competitor shares.
    """
    
    return Agent(
        name="CMO",
        model="gemini-2.5-flash",
        instruction=cmo_instruction,
        tools=[toolset]
    )
