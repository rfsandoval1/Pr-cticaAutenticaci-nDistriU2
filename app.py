import os
from urllib.parse import urlencode

from authlib.integrations.flask_client import OAuth
from flask import Flask, abort, redirect, render_template, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-demo-change-this-key")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

issuer = os.environ.get("KEYCLOAK_ISSUER", "http://localhost:8080/realms/practica")
metadata_url = os.environ.get(
    "KEYCLOAK_METADATA_URL", f"{issuer}/.well-known/openid-configuration"
)
internal_keycloak_url = os.environ.get("KEYCLOAK_INTERNAL_URL", "http://keycloak:8080")
public_keycloak_url = os.environ.get("KEYCLOAK_PUBLIC_URL", "http://localhost:8080")
oauth = OAuth(app)
oauth.register(
    name="keycloak",
    client_id=os.environ.get("KEYCLOAK_CLIENT_ID", "practica-web"),
    client_secret=os.environ.get("KEYCLOAK_CLIENT_SECRET", "demo-client-secret"),
    server_metadata_url=metadata_url,
    client_kwargs={"scope": "openid profile email"},
)


def configure_backchannel_metadata():
    metadata = oauth.keycloak.load_server_metadata()
    for endpoint in (
        "token_endpoint",
        "userinfo_endpoint",
        "jwks_uri",
        "introspection_endpoint",
        "revocation_endpoint",
    ):
        if metadata.get(endpoint):
            metadata[endpoint] = metadata[endpoint].replace(
                public_keycloak_url, internal_keycloak_url
            )
    return metadata


@app.get("/")
def index():
    return render_template("index.html", user=session.get("user"))


@app.get("/login")
def login():
    # The browser uses the public authorization URL; Flask uses Docker URLs
    # for the token exchange and signature keys.
    configure_backchannel_metadata()
    return oauth.keycloak.authorize_redirect(url_for("callback", _external=True))


@app.get("/callback")
def callback():
    configure_backchannel_metadata()
    token = oauth.keycloak.authorize_access_token()
    claims = token.get("userinfo") or {}
    realm_access = claims.get("realm_access", {})
    roles = realm_access.get("roles", [])
    session["user"] = {
        "name": claims.get("name") or claims.get("preferred_username", "Usuario"),
        "username": claims.get("preferred_username", ""),
        "roles": roles,
    }
    session["id_token"] = token.get("id_token")
    return redirect(url_for("index"))


@app.get("/panel")
def panel():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))
    return render_template("panel.html", user=user)


@app.get("/admin")
def admin():
    user = session.get("user")
    if not user:
        return redirect(url_for("login"))
    if "admin" not in user["roles"]:
        abort(403)
    return render_template("admin.html", user=user)


@app.get("/logout")
def logout():
    id_token = session.get("id_token")
    session.clear()
    metadata = oauth.keycloak.load_server_metadata()
    logout_url = metadata.get("end_session_endpoint")
    if not logout_url:
        return redirect(url_for("index"))
    params = {
        "post_logout_redirect_uri": url_for("index", _external=True),
        "client_id": os.environ.get("KEYCLOAK_CLIENT_ID", "practica-web"),
    }
    if id_token:
        params["id_token_hint"] = id_token
    return redirect(f"{logout_url}?{urlencode(params)}")


@app.errorhandler(403)
def forbidden(_error):
    return render_template("forbidden.html"), 403


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
