try:
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.backends import default_backend
    import datetime

    print("Step 1: Generating key...")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048, backend=default_backend())
    print("Step 2: Key generated!")

    print("Step 3: Building certificate...")
    cert = (x509.CertificateBuilder()
        .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, u"localhost")]))
        .issuer_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, u"localhost")]))
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.utcnow())
        .not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(u"localhost")]), critical=False)
        .sign(key, hashes.SHA256(), default_backend()))
    print("Step 4: Certificate built!")

    print("Step 5: Saving key.pem...")
    with open("key.pem", "wb") as f:
        f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()))
    print("Step 6: key.pem saved!")

    print("Step 7: Saving cert.pem...")
    with open("cert.pem", "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    print("Step 8: cert.pem saved!")

    print("Done! cert.pem and key.pem created!")

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()