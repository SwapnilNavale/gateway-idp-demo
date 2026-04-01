Phase 1: Native Keycloak Installation (IdP)
Keycloak is Java-based, so we need a compatible JDK first.

1. Install Java & Keycloak
Open your terminal and run:

Bash
# Install OpenJDK 21 (Recommended for Keycloak 26+)
brew install openjdk@21

# Symlink it so macOS finds it
sudo ln -sfn /usr/local/opt/openjdk@21/libexec/openjdk.jdk /Library/Java/JavaVirtualMachines/openjdk-21.jdk

# Install Keycloak

cd ~/keycloak

curl -LO https://github.com/keycloak/keycloak/releases/download/26.0.0/keycloak-26.0.0.tar.gz

tar -xvzf keycloak-26.0.0.tar.gz

cd keycloak-26.0.0

export KC_BOOTSTRAP_ADMIN_USERNAME=admin
export KC_BOOTSTRAP_ADMIN_PASSWORD=admin

bin/kc.sh build

bin/kc.sh start-dev --http-port 8080

openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -sha256 -days 365 -nodes -subj "/CN=localhost"
 
bin/kc.sh start-dev \
  --https-certificate-file=/Users/swapnilnavale/keycloak/keycloak-26.5.6/cert.pem \
  --https-certificate-key-file=/Users/swapnilnavale/keycloak/keycloak-26.5.6/key.pem \
  --hostname=localhost \
  --https-port=8443
