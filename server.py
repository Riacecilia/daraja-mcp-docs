# Import the FastMCP class so python can speak the Model Context Protocol
from fastmcp import FastMCP

# Import Path so Pythin can find folders and files on my computer
from pathlib import Path

# Import base64 so Python can encode strings into Base64
import base64

# Import datetime and ZoneInfo
from datetime import datetime
from zoneinfo import ZoneInfo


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
    - mpesa_express_request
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

# Registering the generating stk password tool
@mcp.tool()
def generate_stk_password(
    shortcode: str, 
    passkey: str, 
    timestamp: str = "", 
) -> dict:
    """Generate the Base64 password and EAT timestamp required for an STK Push request. """
    # Remove any accidental spaces from inputs
    clean_shortcode= shortcode.strip()
    clean_passkey = passkey.strip()
    clean_timestamp = timestamp.strip()

    # Reject empty credentials
    if clean_shortcode == "" or clean_passkey == "":
        return {"error": "Both 'shortcode' and 'passkey' are required and cannot be empty."}
    
    # If no timestamp is provided, generate one in East Africa time (UTC+3)
    if clean_timestamp == "":
        eat_timezone = ZoneInfo("Africa/Nairobi")
        now_in_eat = datetime.now(eat_timezone)
        clean_timestamp = now_in_eat.strftime("%Y%m%d%H%M%S")
    else:
        # Validate custom timestamp matches strict format YYYYMMDDSS
        if len(clean_timestamp) != 14 or not clean_timestamp.isdigit():
            return {
                "error": (
                    f"Invalid timestamp '{timestamp}'. "
                    "Expected 14 digit EAT format YYYYMMDDSS (for example: '20261207143000'). "
                )
            }
        try:
            datetime.strptime(clean_timestamp, "%Y%m%d%H%M%S")
        except ValueError:
            return {
                "error": (
                    f"Invalid calendar date/time in timestamp '{timestamp}'. "
                    "Expected valid YYYYMMDDSS."
                )
            }

    # Combine the three parts in the exact order Daraja requires
    raw_string = clean_shortcode + clean_passkey + clean_timestamp

    # Convert the text string into raw bytes (required before Base64 encoding)
    raw_bytes = raw_string.encode("utf-8")

    # Encode the bytes into Base64 bytes
    encoded_bytes = base64.b64encode(raw_bytes)

    # Convert the Base64 bytes back into a normal readable string
    password = encoded_bytes.decode("utf-8")

    # Returns both values clearly, ready for developers to paste in the request payload
    return{
        "Password": password, 
        "Timestamp": clean_timestamp, 
        "Timezone": "Africa/Nairobi (EAT/UTC+3)", 
    }

# Register tool 4: lookup_error_code
@mcp.tool()
def lookup_error_code(code: str) -> str:
    """Look up the meaning, root cause and remediation for a Daraja ResultCode or errorCode."""
    
    # Clean up the input by removing spaces and converting to uppercase
    clean_code = code.strip().upper()

    # Reject empty input with a helpful message
    if clean_code == "":
        return "Please provide a ResultCode or errorCode (for example: '1032' or '500.001.1001')."

    # Reject oversized input or unexpected characters (allow only letters, digits, dots, hyphens, underscores)
    if len(clean_code) > 30 or not all(c.isalnum() or c in ".-_" for c in clean_code):
        return "Invalid error code format. Use up to 30 letters, numbers, dots, hyphens, or underscores."

    # Build the path to the error_codes.md file 
    error_doc_path = DOCS_FOLDER / "error_codes.md"

    # Read all lines from error_codes.md
    content = error_doc_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    # Track the active table header and search column 1 (ResultCode) or column 2 (HTTP errorCode)
    current_header = ""
    matched_rows = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|") or stripped.startswith(("| :", "| -", "|:")):
            continue

        cells = [c.replace("*", "").strip().upper() for c in stripped.strip("|").split("|")]

        if cells[0] in ("CODE", "RESULTCODE"):
            current_header = "| Code | Meaning | Root Cause | Remediation |\n| :--- | :--- | :--- | :--- |"
        elif cells[0] == "HTTP STATUS":
            current_header = "| HTTP Status | Daraja errorCode | errorMessage | Root Cause | Remediation |\n| :--- | :--- | :--- | :--- | :--- |"
        elif cells[0] == clean_code or (len(cells) > 1 and cells[1] == clean_code):
            matched_rows.append(f"{current_header}\n{stripped}")

    # If a match was found, return the matching table header + row
    if matched_rows:
        return "\n\n".join(matched_rows)

    # If the code is not in error_codes.md, return a clear refusal instead of guessing
    return (
        f"Code '{clean_code}' was not found in daraja_docs/error_codes.md reference. "
        "Do not guess its meaning—let the developer know this code is not in the current documentation "
        "and advise them to submit a request to the documentation team to have it verified and added."
    )

# Start the MCP server only when this file is run directly
if __name__ == "__main__":
    mcp.run()

