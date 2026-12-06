"""Real mailbox via Microsoft Graph.

Authentication: OAuth 2.0 *device code flow* with MSAL. The CLI prints a
URL and a short code; you sign in from any browser and the terminal gets
a delegated token with Mail.Read — the app can only read mail, and only
as you, after you consent. Tokens are cached locally (gitignored) so you
don't sign in on every run.
"""
import json
from pathlib import Path

import httpx
import msal

from ..config import PROJECT_ROOT
from .base import Email

# "common" lets both personal Microsoft accounts and org accounts sign in,
# matching the app registration's "any directory + personal accounts".
AUTHORITY = "https://login.microsoftonline.com/common"
SCOPES = ["Mail.Read"]
GRAPH = "https://graph.microsoft.com/v1.0"
TOKEN_CACHE = PROJECT_ROOT / ".cache" / "token.json"


class GraphMailProvider:
    def __init__(self, client_id: str) -> None:
        self._cache = msal.SerializableTokenCache()
        if TOKEN_CACHE.exists():
            self._cache.deserialize(TOKEN_CACHE.read_text())
        self._app = msal.PublicClientApplication(
            client_id, authority=AUTHORITY, token_cache=self._cache
        )

    def _save_cache(self) -> None:
        if self._cache.has_state_changed:
            TOKEN_CACHE.parent.mkdir(parents=True, exist_ok=True)
            TOKEN_CACHE.write_text(self._cache.serialize())
            TOKEN_CACHE.chmod(0o600)

    def _get_token(self) -> str:
        # 1) Silent: reuse/refresh a cached token if we have one.
        accounts = self._app.get_accounts()
        if accounts:
            result = self._app.acquire_token_silent(SCOPES, account=accounts[0])
            if result and "access_token" in result:
                self._save_cache()
                return result["access_token"]

        # 2) Interactive: device code flow.
        flow = self._app.initiate_device_flow(scopes=SCOPES)
        if "user_code" not in flow:
            raise SystemExit(f"Could not start device flow: {json.dumps(flow)}")
        print(flow["message"])  # "To sign in, visit ... and enter the code ..."
        result = self._app.acquire_token_by_device_flow(flow)
        if "access_token" not in result:
            raise SystemExit(
                f"Sign-in failed: {result.get('error_description', result)}"
            )
        self._save_cache()
        return result["access_token"]

    def list_inbox(self, limit: int = 10) -> list[Email]:
        token = self._get_token()
        resp = httpx.get(
            f"{GRAPH}/me/mailFolders/Inbox/messages",
            params={
                "$top": limit,
                "$select": "id,subject,from,receivedDateTime,isRead,bodyPreview",
                "$orderby": "receivedDateTime desc",
            },
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        resp.raise_for_status()
        return [
            Email(
                id=m["id"],
                sender=m.get("from", {}).get("emailAddress", {}).get("address", "?"),
                subject=m.get("subject") or "(no subject)",
                received=m.get("receivedDateTime", ""),
                is_read=m.get("isRead", False),
                body_preview=(m.get("bodyPreview") or "").strip(),
            )
            for m in resp.json().get("value", [])
        ]
