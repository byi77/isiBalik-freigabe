"""Signiert erlaubt.txt zu freigabe.json (von der GitHub-Action ausgefuehrt).

Liest den privaten Schluessel aus der Umgebungsvariable FREIGABE_PRIVATE_KEY
(als GitHub-Secret hinterlegt) und erzeugt eine mit ECDSA/P-256 signierte Liste.
isiBalik prueft diese Signatur mit dem eingebauten oeffentlichen Schluessel.
"""
import base64
import json
import os
import time

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

GUELTIG_TAGE = 7  # so lange gilt eine signierte Liste; die Action signiert taeglich neu


def ids_lesen(pfad='erlaubt.txt'):
    ids = []
    with open(pfad, encoding='utf-8') as datei:
        for zeile in datei:
            zeile = zeile.split('#', 1)[0].strip().lower()
            if zeile:
                ids.append(zeile)
    return sorted(set(ids))


def main():
    key_pem = os.environ['FREIGABE_PRIVATE_KEY']
    sk = serialization.load_pem_private_key(key_pem.encode(), password=None)
    if not isinstance(sk, ec.EllipticCurvePrivateKey) or not isinstance(sk.curve, ec.SECP256R1):
        raise ValueError('FREIGABE_PRIVATE_KEY muss ein ECDSA-P-256-Schlüssel sein.')
    ids = ids_lesen()
    jetzt = int(time.time())
    # typ: Domaenentrennung (eine update.json geht nie als Freigabeliste durch und umgekehrt).
    # issued_ts: Client merkt sich den neuesten Stand -> eine alte, abgefangene Liste wird abgelehnt.
    # gueltig_bis: Client lehnt abgelaufene Listen ab -> eine Sperre laesst sich nicht durch
    #              Zurueckspielen einer alten Liste umgehen.
    payload = json.dumps(
        {'typ': 'freigabe', 'v': 2, 'ids': ids,
         'issued': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(jetzt)),
         'issued_ts': jetzt, 'gueltig_bis': jetzt + GUELTIG_TAGE * 86400},
        separators=(',', ':'), sort_keys=True).encode('utf-8')
    sig = sk.sign(payload, ec.ECDSA(hashes.SHA256()))
    out = {'payload_b64': base64.b64encode(payload).decode(),
           'sig_b64': base64.b64encode(sig).decode()}
    with open('freigabe.json', 'w', encoding='utf-8') as datei:
        json.dump(out, datei, indent=2)
    print(f'signiert: {len(ids)} Rechner')


if __name__ == '__main__':
    main()
