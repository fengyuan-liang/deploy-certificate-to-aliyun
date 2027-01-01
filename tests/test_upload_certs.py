import importlib
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_module():
    # Stub aliyunsdk packages so unit tests run without cloud SDK installed.
    for mod_name in (
        "aliyunsdkcore",
        "aliyunsdkcore.client",
        "aliyunsdkcdn",
        "aliyunsdkcdn.request",
        "aliyunsdkcdn.request.v20180510",
        "aliyunsdkcdn.request.v20180510.SetCdnDomainSSLCertificateRequest",
    ):
        if mod_name not in sys.modules:
            sys.modules[mod_name] = types.ModuleType(mod_name)
    sys.modules["aliyunsdkcore.client"].AcsClient = MagicMock
    sys.modules["aliyunsdkcdn.request.v20180510.SetCdnDomainSSLCertificateRequest"].SetCdnDomainSSLCertificateRequest = MagicMock
    sys.modules["aliyunsdkcdn.request.v20180510"].SetCdnDomainSSLCertificateRequest = sys.modules[
        "aliyunsdkcdn.request.v20180510.SetCdnDomainSSLCertificateRequest"
    ]
    if "upload_certs_to_aliyun" in sys.modules:
        return importlib.reload(sys.modules["upload_certs_to_aliyun"])
    return importlib.import_module("upload_certs_to_aliyun")


class TestDomainMatchingAndUpload(unittest.TestCase):
    def setUp(self):
        self.mod = _load_module()

    def test_multiple_cdn_domains_share_single_root_cert_domain(self):
        with tempfile.TemporaryDirectory() as td:
            cert_root = Path(td)
            dom_dir = cert_root / "example.com"
            dom_dir.mkdir()
            (dom_dir / "fullchain.pem").write_text("CERT-DATA", encoding="utf-8")
            (dom_dir / "privkey.pem").write_text("KEY-DATA", encoding="utf-8")

            uploaded = []

            def fake_upload(client, cdn_domain, cert_path, key_path):
                uploaded.append((cdn_domain, cert_path.parent.name))

            env = {
                "ALIYUN_ACCESS_KEY_ID": "ak",
                "ALIYUN_ACCESS_KEY_SECRET": "sk",
                "DOMAINS": "example.com",
                "ALIYUN_CDN_DOMAINS": "example.com,cdn1.example.com,cdn2.example.com",
            }
            with patch.dict("os.environ", env, clear=False),                  patch.object(self.mod, "CERT_DIR", cert_root),                  patch.object(self.mod, "upload_certificate", side_effect=fake_upload):
                rc = self.mod.main()

            self.assertEqual(rc, 0)
            self.assertEqual(
                uploaded,
                [
                    ("example.com", "example.com"),
                    ("cdn1.example.com", "example.com"),
                    ("cdn2.example.com", "example.com"),
                ],
            )

    def test_match_cert_domain_prefers_most_specific_suffix_and_avoids_partial_label(self):
        self.assertEqual(
            self.mod.match_cert_domain("a.sub.example.com", ["example.com", "sub.example.com"]),
            "sub.example.com",
        )
        self.assertEqual(
            self.mod.match_cert_domain("*.example.com", ["example.com"]),
            "example.com",
        )
        # Must not match 'notexample.com' against 'example.com'
        self.assertIsNone(
            self.mod.match_cert_domain("notexample.com", ["example.com"])
        )

    def test_unmatched_cdn_domain_fails_without_blocking_valid_domains(self):
        with tempfile.TemporaryDirectory() as td:
            cert_root = Path(td)
            dom_dir = cert_root / "example.com"
            dom_dir.mkdir()
            (dom_dir / "fullchain.pem").write_text("CERT", encoding="utf-8")
            (dom_dir / "privkey.pem").write_text("KEY", encoding="utf-8")

            uploaded = []
            env = {
                "ALIYUN_ACCESS_KEY_ID": "ak",
                "ALIYUN_ACCESS_KEY_SECRET": "sk",
                "DOMAINS": "example.com",
                "ALIYUN_CDN_DOMAINS": "other.org,cdn.example.com",
            }
            with patch.dict("os.environ", env, clear=False),                  patch.object(self.mod, "CERT_DIR", cert_root),                  patch.object(self.mod, "upload_certificate", side_effect=lambda c, d, cp, kp: uploaded.append(d)):
                rc = self.mod.main()

            self.assertEqual(rc, 1)
            self.assertEqual(uploaded, ["cdn.example.com"])


if __name__ == "__main__":
    unittest.main()
