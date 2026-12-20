import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from modules import (audit, config, database, encryption, hashing, hmac_auth, integrity,
                     reports, signatures, transfer, versioning)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        config.set_data_root(self.root)
        database.init_db()
        self.f = self.root / "a.txt"
        self.f.write_text("hello world\nline2\n")

    def tearDown(self):
        self.tmp.cleanup()
        config.set_data_root(config.APP_DIR)


class Tests(Base):
    def test_sha256(self):
        self.assertEqual(hashing.sha256_file(self.f), hashing.sha256_bytes(self.f.read_bytes()))
        self.assertEqual(hashing.sha256_bytes(b"abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertTrue(hashing.matches(self.f, hashing.sha256_file(self.f))[0])
        with self.assertRaises(ValueError):
            hashing.parse_hash("xyz")

    def test_integrity_and_tamper(self):
        fid = integrity.register(self.f)
        self.assertEqual(integrity.verify(fid)["status"], "VERIFIED")
        self.f.write_text("hello world\nEVIL\n")
        self.assertEqual(integrity.verify(fid)["status"], "TAMPERED")
        self.assertIn("EVIL", integrity.changes(fid))
        self.assertEqual(integrity.restore_baseline(fid)["status"], "VERIFIED")
        self.f.unlink()
        self.assertEqual(integrity.verify(fid)["status"], "MISSING")

    def test_record_altered(self):
        fid = integrity.register(self.f)
        database.execute("UPDATE files SET sha256=? WHERE id=?", ("0" * 64, fid))
        self.assertEqual(integrity.verify(fid)["status"], "RECORD_ALTERED")

    def test_hmac(self):
        for pw in ("", "secret123"):
            rec = hmac_auth.generate(self.f, pw)
            tag = self.root / "t.hmac"
            hmac_auth.save_tag(rec, tag)
            self.assertTrue(hmac_auth.verify(self.f, tag, pw))
            if pw:
                self.assertFalse(hmac_auth.verify(self.f, tag, "wrongpass1"))
            self.f.write_text("changed")
            self.assertFalse(hmac_auth.verify(self.f, tag, pw))
            self.f.write_text("hello world\nline2\n")

    def test_aes(self):
        enc, dec = self.root / "a.enc", self.root / "a.dec"
        encryption.encrypt_file(self.f, enc, "password123")
        encryption.decrypt_file(enc, dec, "password123")
        self.assertEqual(dec.read_bytes(), self.f.read_bytes())
        with self.assertRaises(ValueError):
            encryption.decrypt_file(enc, self.root / "x", "badpassword")
        blob = bytearray(enc.read_bytes()); blob[-5] ^= 1; enc.write_bytes(blob)
        with self.assertRaises(ValueError):
            encryption.decrypt_file(enc, self.root / "x", "password123")
        with self.assertRaises(ValueError):
            encryption.encrypt_file(self.f, enc, "short")

    def test_rsa(self):
        priv, pub = signatures.generate_keypair("k", "passphrase1")
        sig = self.root / "a.sig"
        signatures.sign_file(self.f, priv, "passphrase1", sig)
        self.assertTrue(signatures.verify_file(self.f, pub, sig))
        with self.assertRaises(ValueError):
            signatures.sign_file(self.f, priv, "wrong-pass", sig)
        self.f.write_text("tampered")
        self.assertFalse(signatures.verify_file(self.f, pub, sig))
        with self.assertRaises(ValueError):
            signatures.generate_keypair("k", "passphrase1")

    def test_versions(self):
        self.assertEqual(versioning.add_version(self.f), 1)
        self.assertIsNone(versioning.add_version(self.f))
        self.f.write_text("v2")
        self.assertEqual(versioning.add_version(self.f), 2)
        rows = versioning.list_versions(self.f.resolve())
        versioning.restore(rows[-1]["id"], self.f)
        self.assertEqual(self.f.read_text(), "hello world\nline2\n")
        self.assertIn("-v2", versioning.text_diff(b"v2", b"x", "a", "b").replace("\n", "-"))

    def test_transfer(self):
        ok = transfer.simulate(self.f, encrypt=True)
        self.assertTrue(ok["success"])
        self.assertEqual(Path(ok["destination"]).read_bytes(), self.f.read_bytes())
        self.assertTrue(transfer.simulate(self.f, encrypt=False)["success"])
        for enc in (True, False):
            self.assertFalse(transfer.simulate(self.f, encrypt=enc, attack=True)["success"])

    def test_audit_chain(self):
        audit.log("A", "SUCCESS"); audit.log("B", "FAILED")
        self.assertTrue(audit.verify_chain()[0])
        database.execute("UPDATE audit_log SET status='SUCCESS' WHERE event='B'")
        self.assertFalse(audit.verify_chain()[0])
        out = self.root / "log.csv"
        self.assertEqual(audit.export_csv(out), 2)

    def test_report_and_demo(self):
        integrity.create_tamper_demo()
        integrity.verify_all()
        pdf = reports.generate()
        self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
