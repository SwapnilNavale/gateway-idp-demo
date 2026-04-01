# Install KrakenD via Homebrew
brew install krakend

# Verify it works
krakend version


# Start API Gateway (krakend) (Pass IdP keycloak cert + krakend json)
SSL_CERT_FILE=/Users/swapnilnavale/keycloak/keycloak-26.5.6/cert.pem krakend run -c krakend-openid-sso.json


lsof -i :9443  kill -9 50279 