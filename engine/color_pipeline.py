"""Explicit display-referred sRGB to limited-range BT.709 delivery conversion."""
import argparse, json, subprocess
import numpy as np
import cv2

# RGB canvas is declared display-referred sRGB. This is not a claim that
# every upstream renderer used a linear-light working space.
MATRIX_FILTER = 'scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p'
COLOR_ARGS = ['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
              '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709']


def transfer(x):
    x=np.asarray(x,dtype=np.float64)
    linear=np.where(x<=0.04045,x/12.92,((x+0.055)/1.055)**2.4)
    return np.where(linear<0.018,4.5*linear,1.099*linear**0.45-0.099)


LUT=np.rint(255*transfer(np.arange(256)/255)).clip(0,255).astype(np.uint8)


def encode_rgb709(rgb):
    if rgb.dtype!=np.uint8 or rgb.ndim!=3 or rgb.shape[2]!=3:
        raise ValueError('expected uint8 RGB canvas')
    return cv2.LUT(rgb,LUT)


def assert_metadata(v):
    expected={'color_range':'tv','color_space':'bt709','color_primaries':'bt709','color_transfer':'bt709'}
    if any(v.get(k)!=value for k,value in expected.items()):
        raise ValueError(f'missing or wrong BT.709 metadata: {v}')
    return expected


def selftest():
    # Constant 16x16 blocks avoid chroma-subsampling boundary ambiguity.
    patches=np.array([[0,0,0],[255,255,255],[128,128,128],[255,0,0],[0,255,0],[0,0,255],
                      [32,64,128],[240,180,90],[12,12,12],[80,150,210]],np.uint8)
    rgb=np.tile(patches[None,:,:],(16,1,1)).repeat(16,axis=1)
    w=rgb.shape[1]; h=16
    p=subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
                      '-i','-','-filter_threads','1','-vf',MATRIX_FILTER,'-frames:v','1',
                      '-c:v','rawvideo','-threads','1','-f','rawvideo','-'],input=encode_rgb709(rgb).tobytes(),
                     capture_output=True,check=True)
    y=np.frombuffer(p.stdout[:w*h],np.uint8).reshape(h,w)[8,8::16]
    u=np.frombuffer(p.stdout[w*h:w*h*5//4],np.uint8).reshape(h//2,w//2)[4,4::8]
    v=np.frombuffer(p.stdout[w*h*5//4:],np.uint8).reshape(h//2,w//2)[4,4::8]
    actual=np.stack([y,u,v],axis=-1).astype(int)
    # Independent continuous reference, before the 8-bit LUT quantization.
    x=patches/255.; linear=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
    e=np.where(linear<.018,4.5*linear,1.099*linear**.45-.099)
    luma=e@np.array([.2126,.7152,.0722]); expected=np.rint(np.stack([16+219*luma,
        128+224*(e[:,2]-luma)/(2*(1-.0722)),128+224*(e[:,0]-luma)/(2*(1-.2126))],axis=-1)).astype(int)
    error=int(np.max(np.abs(actual-expected)))
    assert error<=2 and actual[0].tolist()==[16,128,128] and actual[1].tolist()==[235,128,128]
    assert np.all(np.diff(LUT.astype(int))>=0) and LUT[0]==0 and LUT[-1]==255
    return {'status':'PASS_DISPLAY_REFERRED_COLOR_PATCHES','patches':patches.tolist(),'expected_ycbcr':expected.tolist(),
            'actual_ycbcr':actual.tolist(),'max_code_error':error,'scope':'8-bit RGB transfer and limited-range BT.709 YCbCr; not calibrated display or upstream linear-light rendering'}


if __name__=='__main__':
    print(json.dumps(selftest(),indent=2))
