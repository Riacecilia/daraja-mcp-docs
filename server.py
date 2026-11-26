# Import the FastMCP class so python can speak the Model Context Protocol
from fastmcp import FastMCP

# create the MCP server instance and give it a clear name
mcp = FastMCP("daraja-mcp-docs")

# Register this function as an MCP tool that the AI can call
@mcp.tool()
def ping_daraja(name: str = "Developer") -> str:
    """Return a simple greeting to verify the Daraja MCP server is running"""

    #Remove extra spaces at the start or end of the input
    clean_name = name.strip()

    # Keep only the first 50 characters as a basic safety limit
    safe_name = clean_name[:50]

    # Fall back to "Developer" if the user passed an empty string
    if not safe_name:
        safe_name = "Developer"

    # Return the final text greeting
    return f"Hello, {safe_name}! Daraja MCP server is online."

# Start the MCP server only when this file is run directly
if __name__ == "__main__":
    mcp.run()
