import requests
import config

def password_auth(user=config.USER, pw=config.PASSWORD):
    return requests.post(f"{config.URL}/password", json={"user": user, "password": pw}, verify=config.CA)

def apikey_auth(key=config.API_KEY):
    return requests.get(f"{config.URL}/apikey", headers={"X-API-Key": key}, verify=config.CA)

def jwt_login(user=config.USER, pw=config.PASSWORD):
    return requests.post(f"{config.URL}/jwt/login", json={"user": user, "password": pw}, verify=config.CA)

def jwt_data(token):
    return requests.get(f"{config.URL}/jwt/data", headers={"Authorization": f"Bearer {token}"}, verify=config.CA)

def cert_auth(cert="certs/client.crt", key="certs/client.key"):
    return requests.get(f"{config.URL}/cert", cert=(cert, key), verify=config.CA)
