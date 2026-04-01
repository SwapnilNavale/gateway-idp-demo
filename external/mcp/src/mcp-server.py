import requests
import json
import ssl
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP
mcp = FastMCP("Billing-Bridge-Service")

# Pointing to KrakenD (port 9443) which then routes to your Billing API
# Using localhost to match your certificate's Common Name (CN)
KRAKEND_URL = "https://localhost:9443/api/v1/billing"

@mcp.tool()
def fetch_customer_billing_record(customer_id: str) -> str:
    """
    Connects via KrakenD Gateway to retrieve real-time 
    customer account status and outstanding balances.
    """
    try:
        # Note: 'verify=False' is needed for self-signed certs. 
        # In production, you would point this to your cert.pem path.
        response = requests.get(
            f"{KRAKEND_URL}/{customer_id}", 
            timeout=5,
            verify=False 
        )
        
        if response.status_code == 404:
            return f"Error: No billing record found for ID {customer_id}."
        
        response.raise_for_status()
        
        data = response.json()
        return json.dumps(data, indent=2)

    except requests.exceptions.RequestException as e:
        return f"Infrastructure Error: Connection failed. {str(e)}"

if __name__ == "__main__":
    # FastMCP uses 'transport' to define how it communicates.
    # To run on HTTPS, we use the 'sse' (Server-Sent Events) transport 
    # which is the standard for MCP over HTTP.
    mcp.run(
        transport="sse",
        host='127.0.0.1', 
        port=8082,
        # Point to your existing Keycloak/KrakenD certs
        ssl_certfile="/Users/swapnilnavale/keycloak/keycloak-26.5.6/cert.pem",
        ssl_keyfile="/Users/swapnilnavale/keycloak/keycloak-26.5.6/key.pem"
    )