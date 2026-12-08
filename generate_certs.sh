#!/bin/bash
# Generuje: własne CA, certyfikat serwera, certyfikat klienta (czujnika_
set -e
mkdir -p certs && cd certs

# CA
openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=IoT-Test-CA" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign"

# serwer (SAN = localhost)
openssl req -newkey rsa:2048 -nodes -keyout server.key -out server.csr -subj "/CN=localhost"
echo "subjectAltName=DNS:localhost,IP:127.0.0.1" > san.ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 365 -extfile san.ext

# klient podpisany przez CA
openssl req -newkey rsa:2048 -nodes -keyout client.key -out client.csr -subj "/CN=sensor1"
openssl x509 -req -in client.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out client.crt -days 365

# fałszywy klient: samopodpisany, CA go nie zna
openssl req -x509 -newkey rsa:2048 -nodes -keyout fake.key -out fake.crt -days 365 -subj "/CN=sensor1"

rm -f *.csr *.srl san.ext
echo "Certyfikaty wygenerowane w katalogu certs/"
