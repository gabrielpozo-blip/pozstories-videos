# songify.py IN OUT : swaps the own-beat loop for the usual search that fits the user's song
import sys
h=open('sound-hero.py').read().split('\n');s=open(sys.argv[1]).read().split('\n')
i=next(j for j,l in enumerate(h) if l.startswith('E_='));A=h[i:i+2]
k=next(j for j,l in enumerate(s) if l.startswith('lead=int('));s[k:k+2]=A
o='\n'.join(s).replace("10**(-10.5/20)","10**(-8.5/20)");open(sys.argv[2],'w').write(o)
