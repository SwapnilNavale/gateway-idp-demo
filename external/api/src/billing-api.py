from flask import Flask, jsonify, request, abort

app = Flask(__name__)

# --- Mock Database ---
# In a real Pune-tech production app, this would be a Postgres or MongoDB call.
BILLING_DATA = {
    "CUST-101": {
        "customer_name": "Swapnil Navale",
        "plan": "Premium Cloud",
        "balance_inr": 12500.50,
        "status": "Active",
        "last_payment": "2026-03-01"
    },
    "CUST-102": {
        "customer_name": "John Doe",
        "plan": "Standard DevOps",
        "balance_inr": 4500.00,
        "status": "Overdue",
        "last_payment": "2026-02-15"
    }
}

@app.route('/billing/<customer_id>', methods=['GET'])
def get_billing_record(customer_id):
    print(f"[*] Received billing request for ID: {customer_id}")
    
    record = BILLING_DATA.get(customer_id.upper())
    
    if not record:
        return jsonify({"error": "Not Found"}), 404

    user = request.headers.get('X-SAML-User')
    # Change 'cust' to 'customer_id' here:
    return {
        "customer": customer_id, 
        "authenticated_as": user,
        "details": record,
        "status": "success"
    }
    
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "up", "region": "IN-WEST-1"}), 200



if __name__ == '__main__':
    # Running on 8080 as configured in your KrakenD/APISIX setup
    print("--- Billing API Started on Port 7080 ---")
    # app.run(host='127.0.0.1', port=7080, debug=True)
    app.run(host='127.0.0.1', port=7080, ssl_context=('backend-cert.pem', 'backend-key.pem'))
