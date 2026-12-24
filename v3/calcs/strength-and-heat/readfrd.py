import numpy as np
def frd(p):
    steps=[];cur=None
    for l in open(p):
        if l[:5]==' -4  ': cur=(l.split()[1],[],[]); steps.append(cur)
        elif l[:3]==' -1' and cur is not None: cur[1].append(int(l[3:13])); cur[2].append([float(l[13+12*i:25+12*i]) for i in range((len(l.rstrip())-13)//12)])
        elif l[:3]==' -3': cur=None
    return [(a,np.array(b),np.array(c)) for a,b,c in steps]
def vm(s): return np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3]**2+s[:,4]**2+s[:,5]**2))
