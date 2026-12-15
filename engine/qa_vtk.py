"""Conservative bright-pixel geometry-band audit; not a physical phone test."""
import cv2
import numpy as np
from pathlib import Path


def main():
    path=Path('renders/EP001_vtk/preview.mp4')
    cap=cv2.VideoCapture(str(path)); bounds=[]; unsafe=0
    try:
        while True:
            ok,frame=cap.read()
            if not ok: break
            assert frame.shape==(960,540,3)
            y,x=np.where(np.max(frame[278:690],axis=2)>75)
            if not len(x): raise AssertionError('empty bright geometry band')
            bounds.append((int(x.min()),int(x.max()),int(y.min()+278),int(y.max()+278)))
            unsafe+=int(x.min()<43 or x.max()>432)
    finally:
        cap.release()
    assert len(bounds)==120, f'expected 120 frames, got {len(bounds)}'
    print(f'frames={len(bounds)} unsafe_x={unsafe} min={np.min(bounds,axis=0)} max={np.max(bounds,axis=0)}')
    assert unsafe==0


if __name__=='__main__':
    main()
