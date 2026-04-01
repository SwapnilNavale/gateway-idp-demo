

3. GUI Configuration (OIDC)
Go to http://localhost:8080/admin.

Create a Realm: Hover over "Master" (top left) → Create Realm → Name it pune-tech.

Create a Client: * Client ID: apisix-gateway.

Capability Config: Enable Client Authentication (this makes it a "Confidential" client).

Redirect URIs: Set to * (for local dev) or http://localhost:9080/*.

Credentials Tab: Copy the Client Secret. You will need this for APISIX.
KrakenD is incredibly fast and, unlike the others, its Homebrew formula is active and stable for Apple Silicon.

1. Native Installation
Bash




2. The GUI (KrakenD Designer)
KrakenD uses a "Configuration as Code" model. Instead of a locally hosted dashboard that might fail to compile, they provide a powerful Visual Designer:

Go to designer.krakend.io.

This is where you visually build your endpoints, set up rate limiting, and configure OIDC.

When done, you download a single krakend.json file.

3. Configuring OIDC with Keycloak
In the Designer, you don't need a complex plugin. You simply add a JWT Validator to your endpoint:

JWK URL: http://localhost:8080/realms/pune-tech/protocol/openid-connect/certs

Issuer: http://localhost:8080/realms/pune-tech

Roles/Claims: You can specify which Keycloak roles are allowed to access the API.






curl -s -X POST http://localhost:8080/realms/demo-realm/protocol/openid-connect/token -d "client_id=krakend-client" -d "client_secret=CC08cZiwFIb5ONeojjFFe9rIuM5NI6ky" -d "grant_type=client_credentials"



 
curl -i -H "Authorization: Bearer <<token>>" http://localhost:9080/billing/CUST-101




---xxxx---

apikey authentication
clientid - krakend-client-apikey
secretkey - gPbuyeUqERtoQVpml18R6AZlCCdQuopB

https://designer.krakend.io/#!/service
download krakend.json

krakend run -c krakend-apikey.json -d

curl -i -H "X-API-KEY: my-super-secret-api-key-123" http://localhost:9080/billing/CUST-101

  
_____xxxx______


basic auth

 In this specific configuration, Keycloak is completely bypassed.The Flow: Client $\rightarrow$ KrakenD $\rightarrow$ Python API.The Check: KrakenD performs the check locally using its own CPU and the list you provided in krakend.json

Json config change

"extra_config": {
        "auth/basic": {
          "htpasswd": [
            "admin:$apr1$9p2f0v6z$M1R/9/rR6W2vV1vV1vV1v1" 
          ]
        }
    }   
krakend run -c krakend-basicauth.json -d


# Method A: Let Curl handle it
curl -i -u admin:pune-dev-2026 http://localhost:9080/billing/CUST-101

# Method B: Send the raw header (What KrakenD actually sees)
curl -i -H "Authorization: Basic YWRtaW46cHVuZS1kZXYtMjAyNg==" http://localhost:9080/billing/CUST-101


______xxxx_____

Mutual TLS (mTLS auth)

# 1. Create a Root CA (This is your "Trusted Source")
openssl genrsa -out rootCA.key 2048

openssl req -x509 -new -nodes -key rootCA.key -sha256 -days 1024 -out rootCA.crt -subj "/CN=Pune-Dev-CA"

# 2. Create a Client Key and a Certificate Request
openssl genrsa -out client.key 2048

openssl req -new -key client.key -out client.csr -subj "/CN=MyMac-Client"

# 3. Sign the Client Request with your Root CA
openssl x509 -req -in client.csr -CA rootCA.crt -CAkey rootCA.key -CAcreateserial -out client.crt -days 365 -sha256


# This will fail due to missing cert

curl -v --cacert  rootCA.crt --key client.key --cert client.crt https://localhost:9443/billing/CUST-101


# 1. Create a Private Key for the Server
openssl genrsa -out server.key 2048

# 2. Create a Certificate Signing Request (CSR) for the Server
openssl req -new -key server.key -out server.csr -subj "/CN=localhost"

# 3. Sign the Server CSR with your Root CA
openssl x509 -req -in server.csr -CA rootCA.crt -CAkey rootCA.key -CAcreateserial -out server.crt -days 365 -sha256

krakend run -c krakend-mTLSauth.json -d

curl -v --cacert  rootCA.crt --key client.key --cert client.crt https://localhost:9443/billing/CUST-101



http://localhost:8080/realms/demo-realm/protocol/saml/descriptor



 

krankend
 lsof -i :9443
  curl -v http://localhost:9443/health
  history



  ______x_______

SSO using oidc protocol
client - krakend-sso-oid
client-secret - 5yLAfomwNG0tz95yb7cNbzWIAeJ1wrCV

http://localhost:8080/realms/demo-realm/protocol/openid-connect/certs




# Run the billing Api - port 7080
uv run billing-api.py 


# Start API Gateway (krakend) (Pass IdP keycloak cert + krakend json)
SSL_CERT_FILE=/Users/swapnilnavale/keycloak/keycloak-26.5.6/cert.pem krakend run -c krakend-openid-sso.json

# run the keycloak (IdP)  with https endpoing
bin/kc.sh start-dev --https-certificate-file=cert.pem --https-certificate-key-file=key.pem


# IdP token endpoint for user - IdP issues user token
curl -X POST "https://localhost:8443/realms/demo-realm/protocol/openid-connect/token" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "client_id=krakend-client-sso-oid" \
     -d "client_secret=5yLAfomwNG0tz95yb7cNbzWIAeJ1wrCV" \
     -d "grant_type=password" \
     -d "username=testuser" \
     -d "password=Oct@2014"

# IdP token endpoint for service account - IdP issues sa token
curl -X POST "https://localhost:8443/realms/demo-realm/protocol/openid-connect/token" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "client_id=krakend-client-sso-oid" \
     -d "client_secret=5yLAfomwNG0tz95yb7cNbzWIAeJ1wrCV" \
     -d "grant_type=client_credentials"

# Replace <PASTE_TOKEN> with your actual token
curl -v -H "Authorization: Bearer <<Tokenhere>>" http://localhost:9443/billing/CUST-101



curl -k -v -H "Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJ0eGZHZERGNDVRdjc1cFZISDhNT1Jac1M1M2kyVXJxSm9YSlh3VlpnWmhJIn0.eyJleHAiOjE3NzQ0MDgxOTgsImlhdCI6MTc3NDQwNzg5OCwianRpIjoib25ydHJvOjE1OTQxMmRhLWIzZjUtMzUxOS04MGIzLTk4OTdkMTQ3ZTAxNyIsImlzcyI6Imh0dHBzOi8vbG9jYWxob3N0Ojg0NDMvcmVhbG1zL2RlbW8tcmVhbG0iLCJhdWQiOiJrcmFrZW5kLWJpbGxpbmctYXBpIiwic3ViIjoiODg5ZGE4ZmYtYjRjMS00NTEwLWI1MDAtYmVjYzY1YmFlYmFjIiwidHlwIjoiQmVhcmVyIiwiYXpwIjoia3Jha2VuZC1jbGllbnQtc3NvLW9pZCIsInNpZCI6ImRselExVDYzZFF1UXBkU25GekR5OWVUZCIsImFjciI6IjEiLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsidXNlciJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImtyYWtlbmQtY2xpZW50LXNzby1vaWQiOnsicm9sZXMiOlsiYmlsbGluZy1hZG1pbiJdfX0sInNjb3BlIjoicHJvZmlsZSBlbWFpbCIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJuYW1lIjoiU3dhcG5pbCBOYXZhbGUiLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiJ0ZXN0dXNlciIsImdpdmVuX25hbWUiOiJTd2FwbmlsIiwiZmFtaWx5X25hbWUiOiJOYXZhbGUiLCJhcHBfcm9sZXMiOlsiYmlsbGluZy1hZG1pbiJdLCJlbWFpbCI6InN1bnluYXZhbGVvZmZpY2lhbEBnbWFpbC5jb20ifQ.VSV7hbcEbjDsAr4b24ZsTXEWQEae2BafqQA10JYuVA8p6cELbnJ9VmV12zzkYfcaAu0Uw7QqmAPlqWKdnfn1U8c0S2tcOxLTTYonF6G1w0ATJ8TB9RqZxwGdvcDWqrLwhdvlJTHRZPln_CwK85CNWB52aCN73lgr59WfoOFLdkEQjB9Sg2YKhG-6FtN95yJ-SISVtyWYOUyJTDI8S5D2Uii1YyjpRVSv6HNEiD00TV9n6ft2XOC76F8JfoUPou0eHS-PVR4yo-1FYESrO6oKcizVSt5PiTYONTMq48R9OHCDf2ry5TLxuwkELWCrO7mAVLnPmFow8PuW3yZnG4_h3w" https://localhost:9443/billing/CUST-101

eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJ0eGZHZERGNDVRdjc1cFZISDhNT1Jac1M1M2kyVXJxSm9YSlh3VlpnWmhJIn0.eyJleHAiOjE3NzQ0MDc4NjQsImlhdCI6MTc3NDQwNzU2NCwianRpIjoib25ydHJvOjBlZmMxMzVhLTNhMGItZGI2Ny04ZGRhLWM4NmFhZTA0ODY3YyIsImlzcyI6Imh0dHBzOi8vbG9jYWxob3N0Ojg0NDMvcmVhbG1zL2RlbW8tcmVhbG0iLCJhdWQiOiJrcmFrZW5kLWJpbGxpbmctYXBpIiwic3ViIjoiODg5ZGE4ZmYtYjRjMS00NTEwLWI1MDAtYmVjYzY1YmFlYmFjIiwidHlwIjoiQmVhcmVyIiwiYXpwIjoia3Jha2VuZC1jbGllbnQtc3NvLW9pZCIsInNpZCI6IkpDQlFWQVdRZkdUUVRZY3ZlT3VkUHRKSyIsImFjciI6IjEiLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsidXNlciJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImtyYWtlbmQtY2xpZW50LXNzby1vaWQiOnsicm9sZXMiOlsiYmlsbGluZy1hZG1pbiJdfX0sInNjb3BlIjoicHJvZmlsZSBlbWFpbCIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJuYW1lIjoiU3dhcG5pbCBOYXZhbGUiLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiJ0ZXN0dXNlciIsImdpdmVuX25hbWUiOiJTd2FwbmlsIiwiZmFtaWx5X25hbWUiOiJOYXZhbGUiLCJhcHBfcm9sZXMiOlsiYmlsbGluZy1hZG1pbiJdLCJlbWFpbCI6InN1bnluYXZhbGVvZmZpY2lhbEBnbWFpbC5jb20ifQ.ePb2b0gEzswPq6RzMvcKIQonpIyvXu8Qia6gEAB5BeydCTEr9lz7nvVs2OVTieeA0VP79-Lg5IoqOWG5h9FuG7t8s4M6iBDpn-wxcCsZ3UNxD46tA2vhpe7rUOgd4M1myewAvnbBcryaOqAMCvk3VXP2guqoQXHZBpGeWPq6aYM8hFfzuY10ZC_qbs8kJxb6PasK0Lul7M3m_I7wmNUVDsgQsbcI0GapAgVnPioESpx9k34KfZCPuaqU_UtsZ2wfPa_sLCM-DNP1kkfAn0lIL-cms9v4t4X41M6A5qY9YT4Yw1L1at47dMj0AHKI2eql-XYV_2DMR7doc02eAt8dbQ


"tls": {
    "public_key": "/Users/swapnilnavale/keycloak/keycloak-26.5.6/cert.pem",
    "private_key": "/Users/swapnilnavale/keycloak/keycloak-26.5.6/key.pem"
  },


  curl --cacert /Users/swapnilnavale/keycloak/keycloak-26.5.6/cert.pem -v -H "Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJ0eGZHZERGNDVRdjc1cFZISDhNT1Jac1M1M2kyVXJxSm9YSlh3VlpnWmhJIn0.eyJleHAiOjE3NzQ0MDgxOTgsImlhdCI6MTc3NDQwNzg5OCwianRpIjoib25ydHJvOjE1OTQxMmRhLWIzZjUtMzUxOS04MGIzLTk4OTdkMTQ3ZTAxNyIsImlzcyI6Imh0dHBzOi8vbG9jYWxob3N0Ojg0NDMvcmVhbG1zL2RlbW8tcmVhbG0iLCJhdWQiOiJrcmFrZW5kLWJpbGxpbmctYXBpIiwic3ViIjoiODg5ZGE4ZmYtYjRjMS00NTEwLWI1MDAtYmVjYzY1YmFlYmFjIiwidHlwIjoiQmVhcmVyIiwiYXpwIjoia3Jha2VuZC1jbGllbnQtc3NvLW9pZCIsInNpZCI6ImRselExVDYzZFF1UXBkU25GekR5OWVUZCIsImFjciI6IjEiLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsidXNlciJdfSwicmVzb3VyY2VfYWNjZXNzIjp7ImtyYWtlbmQtY2xpZW50LXNzby1vaWQiOnsicm9sZXMiOlsiYmlsbGluZy1hZG1pbiJdfX0sInNjb3BlIjoicHJvZmlsZSBlbWFpbCIsImVtYWlsX3ZlcmlmaWVkIjp0cnVlLCJuYW1lIjoiU3dhcG5pbCBOYXZhbGUiLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiJ0ZXN0dXNlciIsImdpdmVuX25hbWUiOiJTd2FwbmlsIiwiZmFtaWx5X25hbWUiOiJOYXZhbGUiLCJhcHBfcm9sZXMiOlsiYmlsbGluZy1hZG1pbiJdLCJlbWFpbCI6InN1bnluYXZhbGVvZmZpY2lhbEBnbWFpbC5jb20ifQ.VSV7hbcEbjDsAr4b24ZsTXEWQEae2BafqQA10JYuVA8p6cELbnJ9VmV12zzkYfcaAu0Uw7QqmAPlqWKdnfn1U8c0S2tcOxLTTYonF6G1w0ATJ8TB9RqZxwGdvcDWqrLwhdvlJTHRZPln_CwK85CNWB52aCN73lgr59WfoOFLdkEQjB9Sg2YKhG-6FtN95yJ-SISVtyWYOUyJTDI8S5D2Uii1YyjpRVSv6HNEiD00TV9n6ft2XOC76F8JfoUPou0eHS-PVR4yo-1FYESrO6oKcizVSt5PiTYONTMq48R9OHCDf2ry5TLxuwkELWCrO7mAVLnPmFow8PuW3yZnG4_h3w" https://localhost:9443/billing/CUST-101