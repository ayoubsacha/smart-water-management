"""Thin typed wrapper for OWA EPANET 2.2's project-handle, double-precision C ABI."""
from __future__ import annotations
import ctypes as C
from pathlib import Path
import numpy as np

P=C.c_void_p; I=C.c_int; L=C.c_long; D=C.c_double; S=C.c_char_p
# Constants from EPANET 2.2 epanet2_enums.h.
NODECOUNT=0; LINKCOUNT=2; JUNCTION=0; RESERVOIR=1; PIPE=1
EMITTER=3; DEMAND=9; HEAD=10; PRESSURE=11; BASEDEMAND=1
FLOW=8; VELOCITY=9; ITERATIONS=0; RELATIVEERROR=1
LPS=5; EN_NOSAVE=0

class EpanetError(RuntimeError): pass

class Toolkit:
    def __init__(self, path: Path):
        self.lib=C.CDLL(str(path.resolve()))
        sig={
            'EN_getversion':[C.POINTER(I)], 'EN_geterror':[I,S,I],
            'EN_createproject':[C.POINTER(P)], 'EN_deleteproject':[P],
            'EN_open':[P,S,S,S], 'EN_close':[P],
            'EN_getcount':[P,I,C.POINTER(I)], 'EN_getflowunits':[P,C.POINTER(I)],
            'EN_getnodeid':[P,I,S], 'EN_getlinkid':[P,I,S],
            'EN_getnodetype':[P,I,C.POINTER(I)], 'EN_getlinktype':[P,I,C.POINTER(I)],
            'EN_getlinknodes':[P,I,C.POINTER(I),C.POINTER(I)],
            'EN_getnodevalue':[P,I,I,C.POINTER(D)], 'EN_getlinkvalue':[P,I,I,C.POINTER(D)],
            'EN_getstatistic':[P,I,C.POINTER(D)], 'EN_getdemandmodel':[P,C.POINTER(I),C.POINTER(D),C.POINTER(D),C.POINTER(D)],
            'EN_getnumdemands':[P,I,C.POINTER(I)], 'EN_getbasedemand':[P,I,I,C.POINTER(D)],
            'EN_setstatusreport':[P,I], 'EN_openH':[P], 'EN_initH':[P,I],
            'EN_runH':[P,C.POINTER(L)], 'EN_nextH':[P,C.POINTER(L)],'EN_closeH':[P],
        }
        for name,types in sig.items():
            fn=getattr(self.lib,name); fn.argtypes=types;fn.restype=I
        version=I(); self.check('EN_getversion',C.byref(version)); self.version=version.value
    def check(self,name,*args):
        code=getattr(self.lib,name)(*args)
        if code:
            buf=C.create_string_buffer(256);self.lib.EN_geterror(code,buf,len(buf))
            raise EpanetError(f'{name}: code {code}: {buf.value.decode(errors="replace")}')
    def project(self, inp, report): return Project(self,inp,report)

class Project:
    def __init__(self, toolkit, inp, report):
        self.tk=toolkit; self.inp=Path(inp); self.report=Path(report); self.h=P(); self.opened=False; self.hyd=False
    def call(self,name,*args):self.tk.check(name,self.h,*args)
    def __enter__(self):
        self.tk.check('EN_createproject',C.byref(self.h))
        try:
            self.report.parent.mkdir(parents=True,exist_ok=True)
            self.call('EN_open',str(self.inp.resolve()).encode(),str(self.report.resolve()).encode(),b'');self.opened=True
            self.call('EN_setstatusreport',1)
            self.n=self.integer('EN_getcount',NODECOUNT); self.m=self.integer('EN_getcount',LINKCOUNT)
            self.nodes=[self.ident('EN_getnodeid',i) for i in range(1,self.n+1)]
            self.links=[self.ident('EN_getlinkid',i) for i in range(1,self.m+1)]
            self.ntypes=[self.integer('EN_getnodetype',i) for i in range(1,self.n+1)]
            self.ltypes=[self.integer('EN_getlinktype',i) for i in range(1,self.m+1)]
            self.endpoints=[]
            for i in range(1,self.m+1):
                a=I();b=I();self.call('EN_getlinknodes',i,C.byref(a),C.byref(b));self.endpoints.append((self.nodes[a.value-1],self.nodes[b.value-1]))
            if self.integer('EN_getflowunits') != LPS: raise EpanetError('Expected native LPS units')
            return self
        except BaseException:
            self.__exit__(None,None,None);raise
    def __exit__(self,exc_type,exc,tb):
        for enabled,name in [(self.hyd,'EN_closeH'),(self.opened,'EN_close'),(bool(self.h),'EN_deleteproject')]:
            if enabled:
                try:self.call(name)
                except EpanetError:
                    if exc is None:raise
        self.h=P();self.opened=False;self.hyd=False
    def ident(self,name,i):
        b=C.create_string_buffer(64);self.call(name,i,b);return b.value.decode()
    def integer(self,name,*args):
        a=I();self.call(name,*args,C.byref(a));return a.value
    def val(self,name,*args):
        a=D();self.call(name,*args,C.byref(a));return a.value
    def demand_model(self):
        a=I();b=D();c=D();d=D();self.call('EN_getdemandmodel',C.byref(a),C.byref(b),C.byref(c),C.byref(d));return [a.value,b.value,c.value,d.value]
    def values(self,name,count,prop):
        return np.fromiter((self.val(name,i,prop) for i in range(1,count+1)),dtype=float,count=count)
    def steps(self):
        self.call('EN_openH');self.hyd=True;self.call('EN_initH',EN_NOSAVE)
        t=L();step=L()
        while True:
            self.call('EN_runH',C.byref(t))
            yield t.value,self.values('EN_getnodevalue',self.n,PRESSURE),self.values('EN_getnodevalue',self.n,DEMAND),self.values('EN_getlinkvalue',self.m,FLOW),self.val('EN_getstatistic',ITERATIONS),self.val('EN_getstatistic',RELATIVEERROR)
            self.call('EN_nextH',C.byref(step))
            if step.value==0:break
        self.call('EN_closeH');self.hyd=False
