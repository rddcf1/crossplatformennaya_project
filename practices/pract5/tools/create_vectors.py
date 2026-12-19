"""Regenerate three fixed data examples per VM, plus expected answers."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'examples'
DATA={1:[[-8,-3,0,1,4,-9,12,-1],[0,0,-1,1,-100,100,-7,7],[12,23,34,45,56,67,78,89]],
      2:[[0,1,-1,2,-2,3,-3,4],[1,2,3,4,5,6,7,8],[-1,-2,-3,-4,0,1,2,10]],
      3:[[-8,0,7,-1,1],[0,0,0,0,0],[10,-20,30,-40,50]]}
manifest=[]
for variant,vectors in DATA.items():
    ext={1:'asm',2:'json',3:'csv'}[variant]
    for case,values in enumerate(vectors,1):
        name='vector%d_%d'%(variant,case)
        operations=[]
        for i in range(len(values)):
            if variant==1:operations += [('const',[0,200+i]),('read',[1,0]),('const',[2,240+i]),('abs',[2,1])]
            elif variant==2:operations += [('const',[200]),('const',[220]),('read',[200+i]),('pow',[i,0])]
            else:operations += [('sgn',[200+i]),('write',[200+i])]
        if variant==1:text='# abs of 8 values: memory[200:208] -> memory[240:248]\n'+'\n'.join(op+' '+', '.join(map(str,args)) for op,args in operations)+'\n'
        elif variant==2:text=json.dumps([{'op':op,'args':args} for op,args in operations],indent=2)+'\n'
        else:text='\n'.join(','.join([op]+list(map(str,args))) for op,args in operations)+'\n'
        memory={200+i:value for i,value in enumerate(values)}
        if variant==2:memory[220]=153
        (ROOT/(name+'.'+ext)).write_text(text,encoding='utf-8')
        (ROOT/(name+'-memory.json')).write_text(json.dumps(memory,indent=2)+'\n')
        expected=([abs(x) for x in values] if variant==1 else [x**153 for x in values] if variant==2 else [(x>0)-(x<0) for x in values])
        manifest.append({'variant':variant,'name':name,'source':name+'.'+ext,'memory':name+'-memory.json','input':values,'result_address':240 if variant==1 else 200,'expected':expected})
(ROOT/'vectors.json').write_text(json.dumps(manifest,indent=2)+'\n')
