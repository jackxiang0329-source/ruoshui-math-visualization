"""Reconcile pinned native geometry sources without rewriting their original receipts."""
import argparse
import json
from pathlib import Path
from engine.join_alpha import digest, probe, validate, pinned_geometry_sequence


def reconcile(config, out):
    """Check media hashes and stage join inputs from trusted external records.

    The caller must obtain pins from the accepted manifest, not from untrusted
    media. A recovered report is not a new alpha or pixel-sequence audit.
    """
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    index=out/'coverage-index.json'; index.unlink(missing_ok=True)
    spec=(2160,3840,60); asset=config['node_asset']; rows=[]; gaps=[]; cursor=0
    for pin in sorted(config['sections'],key=lambda x:x['interval']):
        a,b=pin['interval']; source=Path(pin['source_path']).resolve()
        if not cursor<=a<b<=45 or any(round(t*60)!=t*60 for t in (a,b)):
            raise ValueError('overlap or invalid interval')
        if a>cursor: gaps.append([cursor,a])
        frames=round((b-a)*60)
        if pin['frames']!=frames or digest(source)!=pin['sha256']:
            raise ValueError(f'media pin mismatch: {source}')
        probe(source,spec,frames,'ffv1','bgra',count=False)
        folder=out/f'{a:05.2f}-{b:05.2f}'; folder.mkdir(exist_ok=True)
        report_path=source.parent/'report.json'
        old_sha=digest(report_path) if report_path.is_file() else None
        expected=pin.get('report_sha256')
        if expected and old_sha==expected:
            report=json.loads(report_path.read_text()); status='ORIGINAL_REPORT_MATCH'
        else:
            report={'status':'RECOVERED_FROM_PINNED_MANIFEST','source_interval':[a,b],
                    'frames':frames,'width':spec[0],'height':spec[1],'fps':spec[2],
                    'node_asset':asset,'growth':True,'alpha_mode':'binary',
                    'distinct_renders':pin['distinct_renders'],'geometry_sha256':pin['sha256'],
                    'alpha_bounds_min':pin['alpha_bounds_min'],'alpha_bounds_max':pin['alpha_bounds_max']}
            if pin.get('geometry_decoded_sequence_sha256'):
                report['geometry_decoded_sequence_sha256']=pin['geometry_decoded_sequence_sha256']
            status='RECOVERED_REPORT_NOT_REAUDITED'
        validate([report],a,b)
        if (report['geometry_sha256']!=pin['sha256'] or report['node_asset']['sha256']!=asset['sha256']
                or not report.get('growth') or report.get('alpha_mode','binary')!='binary'
                or tuple(report[k] for k in ('width','height','fps'))!=spec
                or report['alpha_bounds_min']!=pin['alpha_bounds_min']
                or report['alpha_bounds_max']!=pin['alpha_bounds_max']
                or report['distinct_renders']!=pin['distinct_renders']):
            raise ValueError('report conflicts with manifest pin')
        proof=pin.get('geometry_decoded_sequence_sha256')
        if proof and report.get('geometry_decoded_sequence_sha256',proof)!=proof:
            raise ValueError('decoded sequence conflicts with manifest')
        target=folder/'geometry.mkv'
        if target.exists() or target.is_symlink():
            if not target.is_symlink() or target.resolve()!=source:
                raise ValueError('stage path already occupied')
        else: target.symlink_to(source)
        (folder/'alpha-audit.json').unlink(missing_ok=True)
        if status=='ORIGINAL_REPORT_MATCH':
            (folder/'report.json').write_bytes(report_path.read_bytes())
            audit=source.parent/'alpha-audit.json'
            if audit.is_file():
                current=pinned_geometry_sequence(source.parent,report)
                if proof and current!=proof: raise ValueError('independent audit conflicts with pin')
                (folder/'alpha-audit.json').write_bytes(audit.read_bytes())
        else:
            (folder/'report.json').write_text(json.dumps(report,indent=2)+'\n')
        rows.append({'interval':[a,b],'frames':frames,'source_path':str(source),'sha256':pin['sha256'],
                     'original_report_expected_sha256':expected,'original_report_observed_sha256':old_sha,
                     'report_status':status,'staged_folder':str(folder.resolve()),
                     'staged_report_sha256':digest(folder/'report.json')})
        cursor=b
    if cursor<45: gaps.append([cursor,45])
    total=sum(r['frames'] for r in rows)
    result={'status':'PINNED_MEDIA_HASHES_VERIFIED_NOT_FULL_DECODE','frames':total,'remaining_frames':2700-total,
            'gaps':gaps,'sections':rows,'manifest_commit':config['manifest_commit'],
            'full_master':'NOT_RUN'}
    temp=index.with_suffix('.tmp'); temp.write_text(json.dumps(result,indent=2)+'\n'); temp.replace(index)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('pins'); p.add_argument('out'); a=p.parse_args()
    print(json.dumps(reconcile(json.loads(Path(a.pins).read_text()),a.out),indent=2),flush=True)
