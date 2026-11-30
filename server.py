# Import the FastMCP class so python can speak the Model Context Protocol
from fastmcp import FastMCP

# Import Path so Pythin can find folders and files on my computer
from pathlib import Path

# Point to the 'daraja docs' folder
DOCS_FOLDER = Path(__file__).parent / "daraja_docs"

# List all 5 allowed document names so the AI only reads approved files
ALLOWED_DOCS = [
    "auth",
    "error_codes", 
    "mpesa_express_callback",
    "mpesa_express_query",
    "mpesa_express_request",
]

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

# Registering the second tool that reads the verified Markdown files
@mcp.tool()
def get_daraja_doc(doc_name: str) -> str:
    """Read and return a verified Daraja API markdown document.
    
    Valid doc_name values:
    - auth
    - error_codes
    - mpesa_express_callback
    - mpesa_express_query
    - mpes_express_request
    """

    # Clean up the input (remove spaces, make lowercase, remove '.md' if added)
    clean_doc = doc_name.strip().lower().replace(".md", "")

    # Check if the requested name is in the allowed list
    if clean_doc not in ALLOWED_DOCS:
        return f"Unknown doc '{doc_name}'. Choose one of: {ALLOWED_DOCS}"

    # Build the full file path (for example: daraja_docs/auth.md)
    file_path = DOCS_FOLDER / f"{clean_doc}.md"

    # Read the Markdown file as plain text and send it back to the AI
    return file_path.read_text(encoding="utf-8")

# Start the MCP server only when this file is run directly
if __name__ == "__main__":
    mcp.run()
