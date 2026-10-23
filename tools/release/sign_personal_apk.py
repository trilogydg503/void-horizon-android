"""Sign an existing unsigned APK with a persistent personal key. Never prints secrets.

Keep the key directory and password file together in an encrypted owner backup.
The key is unique to this Android app. Existing keys are reused, never replaced.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess

def require(condition, message):
    """Explicit check: unlike assert, it also runs under `python -O`."""
    if not condition:
        raise SystemExit("REFUSED: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--key-directory', required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    folder = args.key_directory.resolve()
    require(not folder.is_relative_to(root), 'Signing key must be outside the repository')
    require(args.input.is_file() and not args.output.exists(), 'Input APK must exist and the output must be new')
    java = Path(r'C:\Program Files\Android\Android Studio\jbr\bin')
    sdk = Path(r'C:\Users\Owner\AppData\Local\Android\Sdk\build-tools\36.0.0')
    folder.mkdir(parents=True, exist_ok=True)
    # Restrict the directory before putting secret material inside it.
    subprocess.run(['icacls',str(folder),'/inheritance:r','/grant:r',os.environ['USERNAME']+':(OI)(CI)F'],check=True,stdout=subprocess.DEVNULL)
    key, credentials = folder/'void-horizon-android.p12', folder/'credentials.json'
    require(key.exists() == credentials.exists(), 'Incomplete key setup; inspect before retrying')
    if not key.exists():
        password = secrets.token_urlsafe(40)
        credentials.write_text(json.dumps({'password':password,'alias':'void-horizon-android'}),encoding='utf-8')
        env = dict(os.environ,VH_SIGN_PASSWORD=password)
        result = subprocess.run([str(java/'keytool.exe'),'-genkeypair','-keystore',str(key),'-storetype','PKCS12','-alias','void-horizon-android','-keyalg','RSA','-keysize','4096','-validity','10000','-dname','CN=VOID HORIZON Personal Android','-storepass:env','VH_SIGN_PASSWORD','-keypass:env','VH_SIGN_PASSWORD'],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if result.returncode: raise RuntimeError('Key creation failed; retained credentials require inspection')
    secret = json.loads(credentials.read_text())
    env = dict(os.environ,VH_SIGN_PASSWORD=secret['password'])
    args.output.parent.mkdir(parents=True,exist_ok=True)
    signer = sdk/'lib/apksigner.jar'
    subprocess.run([str(java/'java.exe'),'-jar',str(signer),'sign','--ks',str(key),'--ks-key-alias',secret['alias'],'--ks-pass','env:VH_SIGN_PASSWORD','--key-pass','env:VH_SIGN_PASSWORD','--out',str(args.output),str(args.input)],env=env,check=True)
    verified = subprocess.check_output([str(java/'java.exe'),'-jar',str(signer),'verify','--verbose','--print-certs',str(args.output)],text=True)
    print(verified)
    print('APK SHA256',hashlib.sha256(args.output.read_bytes()).hexdigest())
    print('Retain an encrypted backup of the key directory for future updates:',folder)

if __name__ == '__main__':
    main()
