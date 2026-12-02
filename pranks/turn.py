"""Twilio Network Traversal Service token generation.

Runs server-side only. Never expose credentials to the browser.
"""
import logging
import os
from django.conf import settings

logger = logging.getLogger(__name__)


def get_ice_servers(ttl=3600):
    """Return a list of iceServers dicts for RTCPeerConnection.

    Returns [] on any failure so the call can still attempt STUN-only.
    """
    try:
        from twilio.rest import Client
    except ImportError as exc:
        print(f"[TURN] twilio package missing: {exc}", flush=True)
        return []

    account_sid = getattr(settings, "TWILIO_ACCOUNT_SID", "") or os.environ.get("TWILIO_ACCOUNT_SID", "")
    api_key = getattr(settings, "TWILIO_API_KEY", "") or os.environ.get("TWILIO_API_KEY", "")
    api_secret = getattr(settings, "TWILIO_API_SECRET", "") or os.environ.get("TWILIO_API_SECRET", "")

    print(f"[TURN] account_sid set: {bool(account_sid)}, api_key set: {bool(api_key)}, api_secret set: {bool(api_secret)}", flush=True)

    if not account_sid or not api_key or not api_secret:
        print("[TURN] Missing one or more Twilio credentials. Returning [].", flush=True)
        return []

    try:
        client = Client(api_key, api_secret, account_sid)
        token = client.tokens.create(ttl=ttl)
        servers = []
        for s in token.ice_servers:
            entry = {"urls": s.get("urls")}
            if s.get("username"):
                entry["username"] = s["username"]
            if s.get("credential"):
                entry["credential"] = s["credential"]
            servers.append(entry)
        print(f"[TURN] Success. Returning {len(servers)} iceServers.", flush=True)
        return servers
    except Exception as exc:
        print(f"[TURN] Twilio token creation FAILED: {type(exc).__name__}: {exc}", flush=True)
        logger.exception("Twilio TURN token generation failed")
        return []
