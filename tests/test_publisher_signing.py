"""Signing-boundary checks run in the existing independent fixture tool project."""
import subprocess
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / "tests/fixtures/fixture-engineering/connector/.venv/Scripts/python.exe"

CHECK = r'''
import base64,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from scripts.publisher_signing import load_signers,take_secrets,TARGETS
from scripts.verify_artifact import canonical
# Deterministic synthetic fixtures only; never production signing-key generation.
keys=[Ed25519PrivateKey.from_private_bytes(bytes([x])*32) for x in (7,8)]
policy={'schemaVersion':1,'publishers':{}}
encoded={}
for (package,(target,secret)),key in zip(TARGETS.items(),keys):
 policy['publishers'][target]={'publicKey':key.public_key().public_bytes_raw().hex(),'scope':{'repositoryIdentity':'github:XIAOYUGAN666/opendesign-plugins','releasePackages':[package],'marketplacePackages':[]}}
 encoded[package]=base64.b64encode(key.private_bytes_raw()).decode()
if sys.argv[1]=='multi-scope': policy['publishers']['rfem-publisher-v1']['scope']['releasePackages'].append('fixture-skill')
with tempfile.TemporaryDirectory() as folder:
 schema=Path(folder);raw=canonical(policy);(schema/'host-publisher-policy.json').write_bytes(raw)
 inventory={'contracts':{'host-publisher-policy.json':{'owner':'host','source':'apps/desktop/src-tauri/resources/plugins/publisher-trust.v1.json','version':'1','sha256':hashlib.sha256(raw).hexdigest()}}}
 (schema/'owner-contracts.json').write_bytes(canonical(inventory))
 scenario=sys.argv[1]
 if scenario=='historical-id':
  policy['publishers']['publisher-v1']=policy['publishers'].pop('rfem-publisher-v1')
  raw=canonical(policy);(schema/'host-publisher-policy.json').write_bytes(raw);inventory['contracts']['host-publisher-policy.json']['sha256']=hashlib.sha256(raw).hexdigest();(schema/'owner-contracts.json').write_bytes(canonical(inventory))
 if scenario in ('match','multi-scope'):
  signers,reports=load_signers(schema,encoded)
  assert len(signers)==2 and reports[0]['candidateKeyId']=='rfem-publisher-v1'
  assert reports[0]['hostPolicyKeyId']=='rfem-publisher-v1'
  assert reports[1]['hostPolicyKeyId']=='rhino-publisher-v1'
 elif scenario=='deleted-tracked-file':
  from scripts import publisher_signing as boundary
  signers,_=load_signers(schema,encoded);repo=Path(folder)/'deleted-source';(repo/'scripts').mkdir(parents=True)
  with patch.object(boundary,'__file__',str(repo/'scripts/publisher_signing.py')),patch.object(boundary.subprocess,'check_output',return_value=b'deleted.py\0'):
   boundary.reject_tracked_private_material(encoded,signers)
 elif scenario=='sanitized':
  with patch.dict(os.environ,{fields[1]:encoded[p] for p,fields in TARGETS.items()}):
   captured=take_secrets();assert captured==encoded
   observed=subprocess.check_output([sys.executable,'-B','-c','import os;print(any(k.endswith("_PUBLISHER_V1_KEY_B64") for k in os.environ))'])
   assert observed.strip()==b'False'
 elif scenario=='leak-check':
  from scripts import publisher_signing as boundary
  signers,_=load_signers(schema,encoded);repo=schema/'repo';(repo/'scripts').mkdir(parents=True);leak=repo/'subject'
  for private in (encoded['dlubal-rfem'].encode(),keys[0].private_bytes_raw(),keys[0].private_bytes_raw().hex().encode()):
   leak.write_bytes(private)
   with patch.object(boundary,'__file__',str(repo/'scripts/publisher_signing.py')),patch.object(boundary.subprocess,'check_output',return_value=b'subject\0'):
    try:boundary.reject_tracked_private_material(encoded,signers)
    except ValueError as error:assert str(error)=='publisherSecretInRepository'
    else:raise AssertionError('tracked private material accepted')
 else:
  expected='publisherKeyMismatch'
  if scenario=='swapped': encoded['dlubal-rfem'],encoded['rhino']=encoded['rhino'],encoded['dlubal-rfem']
  elif scenario=='missing': encoded['rhino']='';expected='missingPublisherSecret'
  elif scenario=='malformed': encoded['rhino']='not a key';expected='invalidPublisherSecret'
  elif scenario=='wrong-length': encoded['rhino']=base64.b64encode(b'x'*31).decode();expected='invalidPublisherSecret'
  elif scenario=='tampered-export': (schema/'host-publisher-policy.json').write_bytes(raw+b' ');expected='invalidHostPolicyExport'
  elif scenario=='historical-id':expected='invalidHostPolicyExport'
  elif scenario=='wrong-public-key':
   policy['publishers']['rfem-publisher-v1']['publicKey']=keys[1].public_key().public_bytes_raw().hex()
   raw=canonical(policy);(schema/'host-publisher-policy.json').write_bytes(raw);inventory['contracts']['host-publisher-policy.json']['sha256']=hashlib.sha256(raw).hexdigest();(schema/'owner-contracts.json').write_bytes(canonical(inventory))
  elif scenario=='shared':
   encoded['rhino']=encoded['dlubal-rfem'];policy['publishers']['rhino-publisher-v1']['publicKey']=keys[0].public_key().public_bytes_raw().hex()
   raw=canonical(policy);(schema/'host-publisher-policy.json').write_bytes(raw);inventory['contracts']['host-publisher-policy.json']['sha256']=hashlib.sha256(raw).hexdigest();(schema/'owner-contracts.json').write_bytes(canonical(inventory));expected='publisherKeysNotIndependent'
  else: raise AssertionError('unknown scenario')
  try: load_signers(schema,encoded)
  except ValueError as error: assert str(error)==expected,(scenario,str(error))
  else: raise AssertionError('invalid signer accepted')
 # Exercise the actual CLI: no secret values or raw exceptions may reach output.
 env={**os.environ,**{fields[1]:encoded[p] for p,fields in TARGETS.items()}}
 if scenario not in ('sanitized','leak-check','deleted-tracked-file'):
  result=subprocess.run([sys.executable,'-B','scripts/publisher_signing.py','--schemas',str(schema)],env=env,capture_output=True)
  assert result.returncode==(0 if scenario in ('match','multi-scope') else 1)
  assert all(not v or v.encode() not in result.stdout+result.stderr for v in encoded.values())
  if scenario not in ('match','multi-scope'):assert result.stderr.strip()==expected.encode()
print('PASS '+scenario)
'''


class PublisherSigningTests(unittest.TestCase):
    def test_real_skill_candidate_requires_unique_authorized_owner(self):
        script = r'''
import json, subprocess, sys, tempfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from scripts.publisher_signing import sign_skill_draft_candidate
with tempfile.TemporaryDirectory() as folder:
 out=Path(folder)/'candidate'
 subprocess.run([sys.executable,'-B','scripts/build_skill_artifact.py','plugins/dlubal-rhino','--release-sequence','1','--output',str(out)],check=True,capture_output=True)
 archive=next(out.glob('*.zip')); candidate=out/'unsigned-receipt.json'; data=json.loads(candidate.read_text(encoding='utf-8'))
 version=data['release']['pluginVersion']; commit='a'*40; tag='plugin-dlubal-rhino-v'+version
 context={'draft':True,'sourceCommit':commit,'targetCommit':commit,'packageId':'dlubal-rhino','version':version,'tag':tag,'assetUrl':'https://github.com/XIAOYUGAN666/opendesign-plugins/releases/download/'+tag+'/'+archive.name,'archiveDigest':data['archive']['sha256']}
 keys=[Ed25519PrivateKey.from_private_bytes(bytes([n])*32) for n in (7,8)]
 def owner(key,allowed): return {'publicKey':key.public_key().public_bytes_raw().hex(),'scope':{'repositoryIdentity':'github:XIAOYUGAN666/opendesign-plugins','releasePackages':allowed,'marketplacePackages':[]}}
 policy={'publishers':{'rfem-publisher-v1':owner(keys[0],['dlubal-rhino']),'rhino-publisher-v1':owner(keys[1],[])}}
 signers={'dlubal-rfem':keys[0],'rhino':keys[1]}
 signed,result=sign_skill_draft_candidate(archive,candidate,context,policy,signers)
 assert signed['publisherKeyId']=='rfem-publisher-v1' and result['verification']=='signed-draft-candidate'
 policy['publishers']['rfem-publisher-v1']['scope']['releasePackages']=[]
 try: sign_skill_draft_candidate(archive,candidate,context,policy,signers)
 except ValueError: pass
 else: raise AssertionError('missing scope accepted')
 policy['publishers']['rfem-publisher-v1']['scope']['releasePackages']=['dlubal-rhino']
 policy['publishers']['rhino-publisher-v1']['scope']['releasePackages']=['dlubal-rhino']
 try: sign_skill_draft_candidate(archive,candidate,context,policy,signers)
 except ValueError: pass
 else: raise AssertionError('ambiguous scope accepted')
'''
        result = subprocess.run([str(PYTHON), '-B', '-c', script], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_matching_independent_keys_and_safe_failure_modes(self):
        for scenario in ("match", "multi-scope", "deleted-tracked-file", "sanitized", "leak-check", "swapped", "missing", "malformed", "wrong-length", "tampered-export", "shared", "historical-id", "wrong-public-key"):
            with self.subTest(scenario=scenario):
                result = subprocess.run([str(PYTHON), "-B", "-c", CHECK, scenario], cwd=ROOT, capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr.decode())
                self.assertEqual(result.stdout.strip(), ("PASS " + scenario).encode())

    def test_paired_file_cutover_revokes_only_reviewed_versions(self):
        script = r'''
from scripts.publisher_signing import apply_file_cutover, TARGETS
from scripts.sign_envelope import sign_envelope
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
keys = {name: Ed25519PrivateKey.generate() for name in TARGETS}
new = {'rhino':'0.1.47', 'dlubal-rfem':'0.2.10'}
old = {}
for name in keys:
    for v in ('old',new[name]):
        old[name,v] = sign_envelope(dict(packageId=name,pluginVersion=v,publisherKeyId=TARGETS[name][0],revoked=False),keys[name])
old['another','1'] = {'revoked':False}
for prior, proposed, seq in [({},new,39), ({},{'rhino':'0.1.47'},38), ({},{'dlubal-rfem':'0.2.10'},38)]:
    try: apply_file_cutover(old.copy(),proposed,keys,'a09691bfe432abf28797299f8ad986f70d550c6138c724cf075dcb0a23e5b9e2',prior,seq)
    except ValueError: pass
    else: raise AssertionError('unexpected baseline or incomplete pair')
unchanged = old.copy()
apply_file_cutover(unchanged,new,keys,'later',new,39)
assert unchanged==old
for digest in ('wrong', 'a09691bfe432abf28797299f8ad986f70d550c6138c724cf075dcb0a23e5b9e2'):
    result = old.copy()
    if digest=='wrong':
        try: apply_file_cutover(result,new,keys,digest,{},38)
        except ValueError: continue
        raise AssertionError('wrong baseline')
    apply_file_cutover(result,new,keys,digest,{},38)
    for name in keys:
        assert result[name,'old']==sign_envelope(dict(packageId=name,pluginVersion='old',publisherKeyId=TARGETS[name][0],revoked=True),keys[name])
        assert result[name,new[name]]==old[name,new[name]]
    assert result['another','1']==old['another','1']
'''
        result = subprocess.run([str(PYTHON), '-B', '-c', script], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_agent_market_binds_versions_and_rejects_revoked_recommendation(self):
        script = r'''
import json, time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from scripts.sign_envelope import sign_envelope
from scripts.sign_marketplace import sign_portable_market

signer = Ed25519PrivateKey.generate()
now = int(time.time())
schema = json.loads(Path('schemas/agent-plugin-runtime.schema.json').read_bytes())['market']
key = {'publicKey': signer.public_key().public_bytes_raw().hex(), 'revoked': False,
       'notBefore': now - 1, 'expiresAt': now + 60, 'packages': ['example']}
policy = {'keys': {'test': key}, 'marketplaceKeyId': 'test', 'previousSequence': 6}
versions = [sign_envelope({'packageId': 'example', 'pluginVersion': f'{sequence}.0.0',
    'releaseSequence': sequence, 'archiveDigest': 'sha256:' + str(sequence) * 64,
    'archiveUrl': f'https://example.com/{sequence}.zip', 'filesDigest': 'sha256:' + 'a' * 64,
    'revoked': sequence == 3, 'publisherKeyId': 'test'}, signer) for sequence in (1, 2, 3)]
snapshot = json.loads(sign_portable_market(versions, {'example': '2.0.0'}, 7,
    'official', policy, signer, schema=schema))
assert snapshot['releases'] == versions
try:
    sign_portable_market(versions, {'example': '3.0.0'}, 7, 'official', policy, signer, schema=schema)
except ValueError as error:
    assert str(error) == 'invalidRecommendedRelease'
else:
    raise AssertionError('revoked recommendation accepted')
'''
        result = subprocess.run([str(PYTHON), "-B", "-c", script], cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
