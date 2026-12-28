import ctypes as ct, re
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent/'build')
p=ct.c_void_p
b=ct.c_char_p
f=ct.c_double
i=ct.c_int
svg=ct.CDLL('librsvg-2.so.2')
ca=ct.CDLL('libcairo.so.2')
def fun(lib,n,ret,*args):
 x=getattr(lib,n)
 x.argtypes=args
 x.restype=ret
 return x
for name in ['method','upper','b1','b2','decode']:
 data=Path(name+'.svg').read_text()
 assert '<text' not in data
 print(name,sorted(set(re.findall('stroke-width: ([0-9.]+)',data)))[:13])
 width,height=map(float,re.search('width="([.0-9]+)pt" height="([.0-9]+)pt"',data).groups())
 img=fun(svg,'rsvg_handle_new_from_file',p,b,p)((name+'.svg').encode(),None)
 assert img
 fun(svg,'rsvg_handle_set_dpi',None,p,f)(img,72)
 surf=fun(ca,'cairo_pdf_surface_create',p,b,f,f)((name+'.pdf').encode(),width,height)
 ctx=fun(ca,'cairo_create',p,p)(surf)
 area=(f*4)(0,0,width,height)
 assert fun(svg,'rsvg_handle_render_document',i,p,p,p,p)(img,ctx,area,None)
 fun(ca,'cairo_show_page',None,p)(ctx)
 fun(ca,'cairo_destroy',None,p)(ctx)
 fun(ca,'cairo_surface_finish',None,p)(surf)
 assert not fun(ca,'cairo_surface_status',i,p)(surf)
 fun(ca,'cairo_surface_destroy',None,p)(surf)
