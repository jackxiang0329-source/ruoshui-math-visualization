"""Job-bound, atomic PNG checkpoints for native frame renderers.

Only a complete, verified job can emit a final geometry report. A crash
between publishing a PNG and its receipt leaves an unbound PNG; it is
preserved under an orphan name and re-rendered, never counted as complete.
Single writer per output directory.
"""
import hashlib
import json
import os
import struct
from pathlib import Path


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def atomic_json(path, obj):
    path=Path(path)
    pending=path.with_suffix(path.suffix+'.pending')
    with pending.open('w',encoding='utf-8') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2,sort_keys=True)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    pending.replace(path)


def png_header(path, width, height):
    """Validate the native 8-bit RGBA PNG header; full decode in compositor."""
    with Path(path).open('rb') as f:
        h=f.read(33)
    if len(h)!=33 or h[:16]!=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR':
        raise ValueError('invalid PNG header')
    w,h,depth,mode,_,_,_=struct.unpack('>IIBBBBB',h[16:29])
    if (w,h,depth,mode)!=(width,height,8,6):
        raise ValueError('PNG is not native RGBA8')


class FrameCheckpoint:
    def __init__(self, folder, job, states):
        self.folder=Path(folder)
        self.folder.mkdir(parents=True,exist_ok=True)
        self.job=job
        self.states=states
        self.jobfile=self.folder/'job.json'
        self.progress=self.folder/'checkpoint.json'
        self.report=self.folder/'report.json'
        if self.jobfile.exists():
            if json.loads(self.jobfile.read_text())!=job:
                raise ValueError('render job changed; choose another folder')
        else:
            if self.progress.exists() or self.report.exists() or list(self.folder.glob('geometry_*.png')):
                raise ValueError('unbound existing render files; preserve in original folder')
            atomic_json(self.jobfile,job)
        self.job_hash=digest(self.jobfile)
        if self.progress.exists():
            old=json.loads(self.progress.read_text())
            if old['job_sha256']!=self.job_hash:
                raise ValueError('checkpoint job hash mismatch')
            records=old['records']
        else:
            records=[]
        self.records={}
        for row in records:
            f=row['frame']
            if f in self.records:
                raise ValueError('duplicate checkpoint frame')
            self.verify(row)
            self.records[f]=row
        self.reused=len(self.records)
        self.orphans=[]
        # A final PNG without a durable receipt is not trusted. Preserve it and
        # regenerate that exact frame instead of confusing it with an output.
        for f in self.states:
            p=self.path(f)
            if f not in self.records and p.exists():
                i=0
                while (q:=p.with_suffix(f'.orphan-{i}.png')).exists():
                    i+=1
                p.replace(q)
                self.orphans.append(q.name)
        if self.report.exists():
            old=json.loads(self.report.read_text())
            if not self.complete or old['job_sha256']!=self.job_hash or old['frames']!=self.ordered:
                raise ValueError('final report disagrees with checkpoint')

    def path(self, f):
        return self.folder/f'geometry_{f:04}.png'

    @property
    def ordered(self):
        return [self.records[f] for f in self.states if f in self.records]

    @property
    def complete(self):
        return len(self.records)==len(self.states)

    def verify(self,row):
        f=row['frame']
        if f not in self.states or tuple(row[k] for k in ('shot','model_time','sample'))!=self.states[f]:
            raise ValueError('checkpoint frame state mismatch')
        p=self.path(f)
        if row['path']!=p.name or digest(p)!=row['sha256']:
            raise ValueError('checkpoint PNG hash mismatch')
        png_header(p,self.job['width'],self.job['height'])

    def add(self, row):
        f=row['frame']
        if f in self.records:
            raise ValueError('frame already committed')
        self.verify(row)
        self.records[f]=row
        atomic_json(self.progress,{'job_sha256':self.job_hash,'records':self.ordered})

    def finish(self,report):
        if not self.complete:
            raise ValueError('cannot publish incomplete geometry report')
        atomic_json(self.report,dict(report,job_sha256=self.job_hash,frames=self.ordered))
