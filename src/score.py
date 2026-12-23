"""Original procedural soundtrack, 120 BPM. No samples or third-party music."""
from kin import *
import numpy as np,wave

def score():
    fs=48000; n=44*fs;s=np.zeros((n,2));rng=np.random.default_rng(2409);beat=.5
    def add(start,mix,pan=0):
        ix=round(start*fs); k=max(-ix,0);end=min(n,ix+len(mix));
        if ix+k<end:s[ix+k:end]+=mix[k:end-ix,None]*np.array([m.sqrt(1-pan),m.sqrt(1+pan)])
    def t(d):return np.arange(round(d*fs))/fs
    def note(b,key,vol=.23,dec=.62,pan=0,bell=True):
        x=t(min(5*dec,3.8));a=x*m.tau*440*2**((key-69)/12);y=np.sin(a+.1*np.sin(a*1.999))+.24*np.sin(2.002*a)*np.exp(-x*8)
        if bell:y+=.26*np.sin(a*3.02)*np.exp(-x*7)+.18*np.sin(a*4.25)*np.exp(-x*8)+.12*np.sin(1.002*a)
        add(beat*b,y*vol*np.exp(-x/dec)*(1-np.exp(-x*205)),pan)
    def hit(b,level):
        x=t(.32);a=m.tau*(49*x+1.8*(1-np.exp(-29*x)));add(b*beat,level*np.sin(a)*np.exp(-x*15)*np.minimum(1,x*200),0)
    def click(b,weight,pan):
        x=t(.089);r=rng.normal(size=len(x)); r=r-np.roll(r,1);a=x*m.tau*(1780+pan*400)
        add(b*beat,weight*(.17*r*np.exp(-x*268)+(.31*np.sin(a)+.23*np.sin(a*1.39))*np.exp(-x*75)),pan)
    def wash(b,amp):
        x=t(1.22);rn=rng.normal(size=len(x));v=np.convolve(rn,np.ones(11)/5,'same')-np.convolve(rn,np.ones(53)/24,'same');env=np.exp(-np.abs(x-.72)*np.where(x<.72,5.4,12));add(b*beat-.72,amp*env*v,-.2)
    def ratchet(b,pan,level):
        x=t(.12);r=rng.normal(size=len(x));v=np.convolve(r,np.ones(5)/4,'same')
        ring=np.sin(m.tau*846*x)+.44*np.sin(m.tau*1874*x+.13)+.16*np.sin(m.tau*2379*x)
        add(b*beat,level*(v*np.exp(-98*x)+.5*ring*np.exp(-55*x)+.78*np.sin(m.tau*175*x)*np.exp(-54*x)),pan)
        add(b*beat+.026,level*.41*ring*np.exp(-121*x),pan)
    seq=[(33,[57,60,64,71,76]),(33,[57,64,67,71,72]),(29,[53,60,65,69,76]),(36,[55,60,64,67,74]),(31,[55,59,62,69,74])]
    for j in range(22):
        root,ch=seq[[0,1,2,3,4,0,1,2,3,4,2,0,1,2,3,4,0,1,2,4,0,0][j]]
        cut=j in (3,4,5,14,15,16);lvl=.63 if cut else 1
        x=t(2.35);env=np.sin(m.pi*x/2.35)**1.2
        for k in [0,1,2]:
            a=x*m.tau*440*2**((ch[k]-81)/12);add(4*j*beat,.048*env*(np.sin(a)+.8*np.sin(1.004*a)),.37*(k-1))
        note(4*j,root,.265,.82,bell=False);note(4*j+1.5,root+12,.12,.29,bell=False)
        if j==21:note(84,76,.175,.88,-.11);note(85,69,.15,.61,.4);continue
        for l in range(4):
            b=4*j+l
            if l in [0,2] or (not cut and j%2 and l==3):hit(b,.47*lvl if not l else .31*lvl)
            if not cut:click(b+.5,.22,.48);click(b+.75,.072,-.32)
            if b%2==1:click(b,.32*lvl,-.37)
            if j in (0,1,2,11,12,13,19,20):ratchet(b,-.6 if l%2 else .6,.175)
            if j in (6,7,8,9,10):ratchet(b+.25,.39,.078);ratchet(b+.75,-.39,.095)
        for z,k in enumerate(([0,1,4,2,3,1,2,4],[3,2,1,0,1,4,2,0],[1,3,2,1,4,3,2,0])[j%3]):
            if z in (3,7) or (cut and z%2):continue
            note(4*j+z/2,ch[k],(.113 if z%2==0 else .061)*lvl,.37 if z%2==0 else .18,.35*m.cos(z*2.3))
    for b in (6,13,22,29,34,44,55,67,77,84):wash(b,.132);ratchet(b,.1,.23)
    direct=s.copy()
    for sec,gain in [(.185,.11),(.375,.116),(.54,.048),(.75,.045)]:
        k=int(sec*fs);s[k:]+=gain*direct[:-k,::-1]
    s=np.tanh(1.26*s);s[-fs:]*=np.linspace(1,0,fs)[:,None];s*=.86/np.abs(s).max()
    with wave.open(str(TMP/'score.wav'),'wb') as wav:
        wav.setparams((2,2,fs,n,'NONE',''));wav.writeframes((s*32760).astype('<i2').tobytes())
if __name__=='__main__':score()
