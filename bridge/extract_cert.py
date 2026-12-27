#!/usr/bin/env python3
"""Extract the client certificate from a RemoteNOW / VIDAA APK (or .p12).

The extracted PEM pair is written to bridge/certs/ (gitignored — never
commit it; it is Hisense's app credential, for controlling your own TV).

Requires:  py -m pip install cryptography
Usage:     py bridge\\extract_cert.py <path-to-apk-or-p12>
"""
import os
import sys
import zipfile

PASSWORDS = [b"186e990688070325a1c4b0ce275d2388", b"multiscreen123",
             b"ayd6afbj2huf3", b"multiremote", b"remote", b"hisense", b""]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs")


def p12_candidates(path):
    if path.lower().endswith((".p12", ".pfx")):
        yield os.path.basename(path), open(path, "rb").read()
        return
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.lower().endswith((".p12", ".pfx")):
                yield name, z.read(name)
            elif name.lower().endswith(".apk"):  # nested in xapk
                import io
                with zipfile.ZipFile(io.BytesIO(z.read(name))) as inner:
                    for n2 in inner.namelist():
                        if n2.lower().endswith((".p12", ".pfx")):
                            yield f"{name}!{n2}", inner.read(n2)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    from cryptography.hazmat.primitives.serialization import (
        Encoding, NoEncryption, PrivateFormat, pkcs12)
    os.makedirs(OUT, exist_ok=True)
    found = 0
    for name, blob in p12_candidates(sys.argv[1]):
        print(f"candidate: {name} ({len(blob)} bytes)")
        for pw in PASSWORDS:
            try:
                key, cert, _ = pkcs12.load_key_and_certificates(blob, pw)
            except Exception:
                continue
            if key is None or cert is None:
                continue
            stem = os.path.splitext(os.path.basename(name))[0]
            cert_path = os.path.join(OUT, stem + ".crt.pem")
            key_path = os.path.join(OUT, stem + ".key.pem")
            open(cert_path, "wb").write(
                cert.public_bytes(Encoding.PEM))
            open(key_path, "wb").write(key.private_bytes(
                Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()))
            print(f"  OK password={pw!r} subject={cert.subject.rfc4514_string()}")
            print(f"  not_before={cert.not_valid_before_utc} "
                  f"not_after={cert.not_valid_after_utc}")
            print(f"  wrote {cert_path}\n  wrote {key_path}")
            found += 1
            break
        else:
            print("  no known password worked")
    if not found:
        sys.exit("No certificate extracted. Is this the RemoteNOW APK "
                 "(com.hisense.tv.remotenow)?")


if __name__ == "__main__":
    main()
