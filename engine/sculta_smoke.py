"""Strict Sculta -> GLB -> Blender integration smoke test. No silent fallback."""
import argparse
from pathlib import Path
import subprocess
import struct
import json
import hashlib
import shutil


def run(cmd, log):
    proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,check=False,timeout=120)
    log.write_text(proc.stdout,encoding='utf-8')
    if proc.returncode:
        raise RuntimeError(f'Command failed ({proc.returncode}); see {log}')
    return proc.stdout


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--sculta',default='sculta',help='Path to an installed, pinned Sculta executable')
    p.add_argument('--blender',default='blender')
    p.add_argument('--out',type=Path,default=Path('renders/sculta_smoke'))
    a=p.parse_args()
    out=a.out.resolve(); out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').unlink(missing_ok=True)
    if not shutil.which(a.sculta) or not shutil.which(a.blender):
        raise SystemExit('BLOCKED: install both Sculta and Blender; no fallback claimed')
    # Sculta documents metres as the default GLB scale.
    canonical_source=Path(__file__).resolve().parents[1]/'episodes'/'EP001'/'vertex.sculta'
    source=out/'sphere.sculta'
    shutil.copyfile(canonical_source, source)
    asset=out/'sphere.glb'
    asset.unlink(missing_ok=True)
    run([a.sculta,'--version'],out/'sculta_version.log')
    run([a.blender,'--version'],out/'blender_version.log')
    run([a.sculta,'eval','--strict','--out',str(asset),str(source)],out/'sculta_export.log')
    content=asset.read_bytes()
    if len(content)<20 or struct.unpack('<4sII',content[:12])!=(b'glTF',2,len(content)):
        raise RuntimeError('Invalid GLB 2.0 header/length')
    script=Path(__file__).with_name('blender_import_check.py').resolve()
    run([a.blender,'-b','--python-exit-code','1','-P',str(script),'--',str(asset)],out/'blender_import.log')
    report={'status':'PASS','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'glb_sha256':hashlib.sha256(content).hexdigest(),'bytes':len(content)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(report)


if __name__=='__main__':
    main()
