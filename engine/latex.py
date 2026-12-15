"""Compile genuine TeX to PDF and rasterize a high-resolution alpha mask."""
from pathlib import Path
import subprocess
from PIL import Image, ImageOps


def compile_formula(formula, output):
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    tex = output.with_suffix('.tex')
    tex.write_text(r'\documentclass[border=2pt]{standalone}' + '\n' +
                   r'\usepackage{amsmath,amssymb,lmodern}' + '\n' +
                   r'\begin{document}$\displaystyle ' + formula + r'$\end{document}', encoding='utf-8')
    subprocess.run(['pdflatex', '-halt-on-error', '-interaction=nonstopmode', tex.name],
                   cwd=output.parent, check=True, stdout=subprocess.DEVNULL)
    log = tex.with_suffix('.log').read_text(errors='replace')
    if 'Missing character:' in log:
        raise RuntimeError('TeX missing glyph: ' + str(tex))
    subprocess.run(['pdftoppm', '-r', '600', '-gray', '-png', '-singlefile',
                    str(tex.with_suffix('.pdf')), str(output.with_suffix(''))], check=True)
    mask = ImageOps.invert(Image.open(output).convert('L'))
    bbox = mask.getbbox()
    if bbox is None:
        raise RuntimeError('empty TeX image')
    mask = mask.crop(bbox)
    rgba = Image.new('RGBA', mask.size, (240, 244, 255, 255))
    rgba.putalpha(mask)
    rgba.save(output)
    return rgba
