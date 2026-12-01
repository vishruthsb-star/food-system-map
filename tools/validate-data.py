"""Validate network-data.js through a tiny Node JSON bridge."""
import subprocess, json, sys
ROOT=__import__('pathlib').Path(__file__).resolve().parent.parent
js="""const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);vm.runInContext(fs.readFileSync('data.js','utf8')+fs.readFileSync('network-data.js','utf8')+';globalThis.out={BARRIERS,ASSETS,SOLUTIONS,ACTORS,order:CLUSTERS.map(n=>CLUSTER_IDS[n])}',c);console.log(JSON.stringify(c.out))"""
d=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT,text=True)); order=d.pop('order'); sets={k:{x['id'] for x in v} for k,v in d.items()}; errors=[]
barrier_clusters={b['id']:b['cluster'] for b in d['BARRIERS']}
for x in d['ASSETS']+d['SOLUTIONS']:
 if not x['barriers'] or any(i not in sets['BARRIERS'] for i in x['barriers']):errors.append('bad barrier '+x['id'])
 positions=[order.index(barrier_clusters[i]) for i in x['barriers'] if i in barrier_clusters]
 if positions and max(positions)-min(positions)>2:errors.append('cluster span > 2: '+x['id']+' '+str(sorted({barrier_clusters[i] for i in x['barriers'] if i in barrier_clusters})))
for x in d['ACTORS']:
 if not x['solutions'] or any(i not in sets['SOLUTIONS'] for i in x['solutions']):errors.append('bad solution '+x['id'])
for x in sum(d.values(),[]):
 if len(x['name'])>110 or len(x['desc'])>110:errors.append('length '+x['id'])
clusters={x['cluster'] for x in d['BARRIERS']}
for c in clusters:
 if not any(c in [next(b['cluster'] for b in d['BARRIERS'] if b['id']==i) for i in x['barriers']] for x in d['ASSETS']):errors.append('no asset '+c)
 if sum(c in [next(b['cluster'] for b in d['BARRIERS'] if b['id']==i) for i in x['barriers']] for x in d['SOLUTIONS'])<2:errors.append('few solutions '+c)
print({k:len(v) for k,v in d.items()});print('cross-cluster', [x['name'] for x in d['ASSETS']+d['SOLUTIONS'] if len({next(b['cluster'] for b in d['BARRIERS'] if b['id']==i) for i in x['barriers']})>1]);
if errors: print(*errors,sep='\n');sys.exit(1)
print('PASS')
