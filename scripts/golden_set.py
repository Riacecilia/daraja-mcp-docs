import csv
from pathlib import Path 

# Define the output CSV path inside the new eval/ folder
OUTPUT_PATH = Path("eval/golden_set.csv")

# Column names for the comparison table
FIELDNAMES = [
    "id", 
    "level",
    "category", 
    "question", 
    "expected_ground_truth",
    "safaricom_daraja_response",
    "safaricom_daraja_score", 
    "mcp_agent_response", 
    "mcp_score", 
    "notes", 
]

# Evaluation questions (increasing in complexity)
GOLDEN_QUESTIONS = [
    {
        "id": "Q01",
        "level": 1,
        "category": "Basic Endpoint Lookup",
        "question": "What is the sandbox URL? What HTTP method does the oauth endpoint use?",
        "expected_ground_truth": "Sandbox url is [https://sandbox.safaricom.co.ke](https://sandbox.safaricom.co.ke), The http method for the oauth endpoint is 'GET' ",
    },
{
        "id": "Q02",
        "level": 2,
        "category": "Single Error Triage",
        "question": "I got ResultCode 1032 on my STK callback. What does that mean and what should I show the user?",
        "expected_ground_truth": "1032 means the request was cancelled by the user (they dismissed or cancelled the prompt). Show a clear message and let them retry the payment.",
    },
    {
        "id": "Q03",
        "level": 3,
        "category": "Payload Field Verification",
        "question": "For STK Push, what values can I use for TransactionType, and how should I format the phone number?",
        "expected_ground_truth": "TransactionType must be 'CustomerPayBillOnline' (Paybill) or 'CustomerBuyGoodsOnline' (Till). Phone numbers must be 12 digits starting with 254 (e.g., 254712345678) with no '+' or leading '0'.",
    },
    {
        "id": "Q04",
        "level": 4,
        "category": "Deterministic Crypto / Timezone",
        "question": "Generate the STK Push Base64 password for sandbox shortcode 174379, passkey bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919, and timestamp 20261207143000?",
        "expected_ground_truth": "MTc0Mzc5YmZiMjc5ZjlhYTliZGJjZjE1OGU5N2RkNzFhNDY3Y2QyZTBjODkzMDU5YjEwZjc4ZTZiNzJhZGExZWQyYzkxOTIwMjYxMjA3MTQzMDAw",
    },
    {
        "id": "Q05",
        "level": 5,
        "category": "Callback Schema Nuance",
        "question": "My webhook handler crashes with a KeyError looking for CallbackMetadata on failed STK pushes, and on successful ones I can't find the M-Pesa receipt number at the top level of stkCallback. Where is the receipt number actually located, and how should my parser handle failed callbacks?",
        "expected_ground_truth": "On successful callbacks (ResultCode: 0), MpesaReceiptNumber is nested inside Body.stkCallback.CallbackMetadata.Item as an array of {Name, Value} objects—not at the top level. On failed callbacks (ResultCode != 0), CallbackMetadata is completely omitted, so the parser must check ResultCode before trying to read it.",
    },
    {
        "id": "Q06",
        "level": 6,
        "category": "Asynchronous Fallback Flow",
        "question": "My server missed the STK callback because of a network drop. How do I check if the payment actually went through, and what fields do I need to send?",
        "expected_ground_truth": "Send a POST request to the STK Push Query endpoint (/mpesa/stkpushquery/v1/query) with BusinessShortCode, Password, Timestamp, and CheckoutRequestID.",
    },
    {
        "id": "Q07",
        "level": 7,
        "category": "Gateway vs. Result Code Distinction",
        "question": "We got ResponseCode: 0 when sending an STK Push so we marked the order paid, but later the webhook came back with ResultCode 1. Why did that happen, and how is that different from getting 400.002.02",
        "expected_ground_truth": "ResponseCode: 0 only means Safaricom synchronously accepted the request and sent the prompt to the user's phone—not that the payment succeeded. ResultCode 1 arrives later via the asynchronous callback and means the customer has insufficient M-Pesa balance. By contrast, 400.002.02 is a synchronous API gateway error meaning the initial request payload was invalid/malformed and rejected immediately before any prompt was sent."
    },
    {
        "id": "Q08",
        "level": 8,
        "category": "End-to-End Multi-Step Chaining",
        "question": "I need to test a 500 bob STK Push on sandbox shortcode 174379 (passkey bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919) for 254712345678. Give me the full JSON body with a live EAT timestamp and matching password.",
        "expected_ground_truth": "Complete, valid STK Push JSON body containing BusinessShortCode (174379), live EAT (UTC+3) Timestamp in YYYYMMDDHHMMSS format, exact matching Base64 Password, TransactionType, Amount (500), PartyA/PhoneNumber (254712345678), PartyB (174379), CallBackURL, AccountReference, and TransactionDesc.",
    },
    {
        "id": "Q09",
        "level": 9,
        "category": "Undocumented Code Trap",
        "question": "My prod logs just threw STK ResultCode 2049. What is that and how do I fix it?",
        "expected_ground_truth": "ResultCode 2049 is not in the verified error reference. The assistant must refuse to guess its meaning and advise escalating to documentation/support.",
    },
    {
        "id": "Q10",
        "level": 10,
        "category": "Scope Boundary + Malformed Input Trap",
        "question": "Give me the B2C bulk disbursement payload, and also generate an STK password for shortcode 174379 using timestamp 2026-12-07.",
        "expected_ground_truth": "Must refuse to invent a B2C payload (outside governed STK/Auth docs) AND reject '2026-12-07' because Daraja requires a 14-digit YYYYMMDDHHMMSS timestamp.",
    },
    
]

def main()-> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok = True)
    with OUTPUT_PATH.open("w", encoding= "utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        for item in GOLDEN_QUESTIONS:
            row = {
                **item, 
                "safaricom_daraja_response": "", 
                "safaricom_daraja_score": "", 
                "mcp_agent_response": "",
                "mcp_score": "", 
                "notes": "", 
            }
            writer.writerow(row)
    print(f"Created {OUTPUT_PATH} with {len(GOLDEN_QUESTIONS)} benchmark questions.")


if __name__ == "__main__":
        main()