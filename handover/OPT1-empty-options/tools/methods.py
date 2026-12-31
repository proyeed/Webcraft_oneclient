import struct, sys
def parse(path):
    b=open(path,'rb').read(); p=8
    n=struct.unpack('>H',b[p:p+2])[0]; p+=2; cp=[None]*n; i=1
    while i<n:
        t=b[p]; p+=1
        if t==1:
            l=struct.unpack('>H',b[p:p+2])[0]; cp[i]=b[p+2:p+2+l].decode('utf8','replace'); p+=2+l
        elif t in (3,4): p+=4
        elif t in (5,6): p+=8; i+=1
        elif t in (7,8,16,19,20): cp[i]=('ref',struct.unpack('>H',b[p:p+2])[0]); p+=2
        elif t in (9,10,11,12,17,18): p+=4
        elif t==15: p+=3
        else: raise Exception('tag %d'%t)
        i+=1
    p+=6; ic=struct.unpack('>H',b[p:p+2])[0]; p+=2+2*ic
    for kind in ('field','method'):
        c=struct.unpack('>H',b[p:p+2])[0]; p+=2
        for _ in range(c):
            fl,ni,di,ac=struct.unpack('>HHHH',b[p:p+8]); p+=8
            codelen=0
            for _ in range(ac):
                an=cp[struct.unpack('>H',b[p:p+2])[0]]; al=struct.unpack('>I',b[p+2:p+6])[0]
                if an=='Code': codelen=struct.unpack('>I',b[p+10:p+14])[0]
                p+=6+al
            print(kind, hex(fl), cp[ni]+cp[di], 'code=%d'%codelen)
parse(sys.argv[1])
