"""Candidate Nginx in an ephemeral offline container; never touches production."""
from pathlib import Path
import subprocess
import os

IMAGE=os.environ.get("OTT_INSTAGRAM_NGINX_IMAGE", "sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01")


def test_nginx_candidate_redacts_normalized_redirect_and_malformed_paths(tmp_path):
    source=Path(os.environ.get("OTT_INSTAGRAM_NGINX_CONFIG", str(Path(__file__).resolve().parents[1]/"frontend/nginx.conf"))).read_text(encoding="utf-8")
    # Change only the test upstream to a loopback stub inside the isolated container.
    fixture=source.replace("set $api_upstream http://api:8000;","set $api_upstream http://127.0.0.1:8000;")
    fixture+='\nserver { listen 127.0.0.1:8000; access_log /var/log/nginx/access.log credential_safe; error_log /dev/null; return 200 "offline stub"; }\n'
    config=tmp_path/"default.conf";config.write_text(fixture,encoding="utf-8")
    script="""set -eu
nginx -t
nginx
for route in '/api/v1/instagram/callback' '/api/v1/instagram/callback/' '/api//v1/instagram//callback' '/api/v1/instagram/%63allback' '/api/v1/instagram/../instagram/callback' '/api/v1/instagram/callback/SYNTHETIC_CODE' '/malformed'; do
  wget -q -O /dev/null --header 'X-Forwarded-Proto: https' --header 'Cookie: synthetic=SYNTHETIC_COOKIE' --header 'Authorization: Bearer SYNTHETIC_TOKEN' "http://127.0.0.1${route}?code=SYNTHETIC_CODE&state=SYNTHETIC_STATE&client_secret=SYNTHETIC_SECRET" 2>/dev/null || true
done
# Exercise server-level redirect before location selection.
wget -q -O /dev/null --max-redirect=0 --header 'X-Forwarded-Proto: http' 'http://127.0.0.1/api/v1/instagram/callback/?code=SYNTHETIC_CODE' 2>/dev/null || true
nginx -s quit
"""
    result=subprocess.run(["docker","run","--rm","--network","none","--entrypoint","sh",
        "--mount",f"type=bind,source={config.resolve()},target=/etc/nginx/conf.d/default.conf,readonly",IMAGE,"-c",script],
        capture_output=True,text=True,timeout=30)
    diagnostic=result.stdout+result.stderr
    assert result.returncode==0, "Offline Nginx fixture failed; diagnostic withheld"
    assert "syntax is ok" in diagnostic
    assert "/api/v1/instagram/callback" in diagnostic
    assert ("SYNTHETIC_" in diagnostic) is False, "Candidate Nginx exposed a synthetic credential; raw diagnostic withheld"
