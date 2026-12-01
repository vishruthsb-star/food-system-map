/* Map positions live on wrappers; reusable components retain their own styling. */
const R_INNER=500,A0=6,A1=174,PAD=40,stage=document.querySelector('#overview-stage'),svg=document.querySelector('#edges'),viewport=document.querySelector('#viewport'),NS='http://www.w3.org/2000/svg';let W=1,H=1,ready=false;const nodes={},edges=[],state={hover:null,pinned:null,edgeHover:null},cache=new Map(),clusterNameForId=id=>Object.keys(CLUSTER_IDS).find(n=>CLUSTER_IDS[n]===id),polar=(r,d)=>{const a=d*Math.PI/180;return{cx:assertFinite('polar cx',-r*Math.cos(a)),cy:assertFinite('polar cy',-r*Math.sin(a))}};
function assertFinite(label,value){if(!Number.isFinite(value))throw new Error(`Non-finite ${label}: ${value}`);return value}
function comp(kind,name){if(kind==='asset')return createAssetNode(name);if(kind==='solution'||kind==='actor')return createSolutionNode(name,kind==='solution'?'proposed':'existing');const e=document.createElement('button');e.type='button';if(kind==='cluster'){e.className='halo';e.setAttribute('role','button');e.dataset.clusterId=CLUSTER_IDS[name];e.innerHTML='<span class="halo__core"><span class="halo__label pn"></span></span>';e.querySelector('.halo__label').textContent=name}else{e.className='pill';e.innerHTML='<span class="pill__badge pn"></span><span class="pill__label pn"></span>';e.querySelector('.pill__label').textContent=name}return e}
function measure(list){
  const sizer=document.createElement('div');
  sizer.className='map-sizer';document.body.append(sizer);
  try {
    for(const node of list){
      const key=node.key;
      sizer.append(node.el);
      const font=getComputedStyle(node.el.querySelector('.pn')||node.el).font;
      if(cache.get(key)?.font!==font){
        const rect=node.el.getBoundingClientRect();
        if(!(rect.width>0&&rect.height>0))throw Error('Invalid measured size for '+key);
        cache.set(key,{font,w:assertFinite(key+' width',rect.width),h:assertFinite(key+' height',rect.height)});
      }
      const size=cache.get(key);
      if(!size)throw Error('Missing measured size for '+key);
      Object.assign(node,{cacheKey:key,w:size.w,h:size.h});
    }
  }finally{sizer.remove()}
}
function mount(n){const w=document.createElement('div');w.className='map-node';w.dataset.id=n.key;w.append(n.el);stage.append(w);n.wrap=w;n.el.onclick=e=>{e.stopPropagation();if(n.kind==='cluster')openCluster(n.name);else if(n.kind==='vision'){state.pinned=state.pinned===n.key?null:n.key;state.hover=state.pinned;render()}else Drawer.open({title:n.name,sections:[{type:'text',heading:n.name,body:n.item.desc}]},n.el)};n.el.onmouseenter=()=>{if(!state.pinned&&n.kind!=='cluster'){state.hover=n.key;render()}};n.el.onmouseleave=()=>{if(!state.pinned){state.hover=null;render()}}}
function end(n,x,y){const dx=x-n.x,dy=y-n.y,s=Math.min(n.w/2/(Math.abs(dx)||1e-9),n.h/2/(Math.abs(dy)||1e-9));return[n.x+dx*s,n.y+dy*s]}
function segmentHits(a,b,box) {
  let near=0,far=1;
  for(const [i,center,size] of [[0,box.x,box.w],[1,box.y,box.h]]){
    const low=center-size/2-2,high=center+size/2+2,delta=b[i]-a[i];
    if(!delta){if(a[i]<low||a[i]>high)return false;continue}
    const t=(low-a[i])/delta,u=(high-a[i])/delta;
    near=Math.max(near,Math.min(t,u));far=Math.min(far,Math.max(t,u));
    if(near>far)return false;
  }
  return true;
}
// Find the shortest visible path via clearance corners only when the chord is obstructed.
function route(a,b){
  const boxes=Object.values(nodes).filter(n=>n!==a&&n!==b);
  const points=[[a.x,a.y],[b.x,b.y]];
  const clear=(p,q)=>!boxes.some(box=>segmentHits(p,q,box));
  if(clear(...points))return points;
  for(const box of boxes)for(const dx of [-1,1])for(const dy of [-1,1])
    points.push([box.x+dx*(box.w/2+4),box.y+dy*(box.h/2+4)]);
  const dist=points.map(()=>Infinity),prev=[],done=new Set();dist[0]=0;
  while(true){
    let i=-1;for(let j=0;j<points.length;j++)if(!done.has(j)&&(i<0||dist[j]<dist[i]))i=j;
    if(i<0||!Number.isFinite(dist[i]))throw Error('Cannot route '+a.key+' -> '+b.key);
    if(i===1)break;done.add(i);
    for(let j=0;j<points.length;j++)if(!done.has(j)){
      const d=dist[i]+Math.hypot(points[i][0]-points[j][0],points[i][1]-points[j][1]);
      if(d<dist[j]&&clear(points[i],points[j])){dist[j]=d;prev[j]=i}
    }
  }
  const path=[];for(let i=1;i!==undefined;i=prev[i])path.unshift(points[i]);return path;
}
function edge(a,b,type){
  const start=end(a,b.x,b.y);
  const length=Math.hypot(b.cx,b.cy)||1;
  const outward=[b.cx/length,b.cy/length];
  const direction=type==='vision'?1:-1;
  const finish=type==='actor'?end(b,a.x,a.y):[b.x+direction*outward[0]*b.w/2,b.y+direction*outward[1]*b.h/2];
  const distance=Math.hypot(finish[0]-start[0],finish[1]-start[1]);
  const k=.4*distance, alen=Math.hypot(a.cx,a.cy)||1;
  let first=[start[0]-direction*a.cx/alen*k,start[1]-direction*a.cy/alen*k];
  let second=[finish[0]+direction*outward[0]*k,finish[1]+direction*outward[1]*k];
  const home=type==='actor'&&a.placement?.home===b.key;
  if(!home&&(mapState.get().showAssets||mapState.get().showSolutions)){
    const boxes=Object.values(nodes).filter(n=>n!==a&&n!==b);
    const chord=[(finish[0]-start[0])/distance,(finish[1]-start[1])/distance],normal=[-chord[1],chord[0]];
    const clearance=(c1,c2)=>{
      let worst=Infinity;
      for(let i=1;i<100;i++){
        const t=i/100,u=1-t,x=u*u*u*start[0]+3*u*u*t*c1[0]+3*u*t*t*c2[0]+t*t*t*finish[0],y=u*u*u*start[1]+3*u*u*t*c1[1]+3*u*t*t*c2[1]+t*t*t*finish[1];
        for(const n of boxes){const dx=Math.abs(x-n.x)-n.w/2,dy=Math.abs(y-n.y)-n.h/2;worst=Math.min(worst,Math.hypot(Math.max(dx,0),Math.max(dy,0))+Math.min(Math.max(dx,dy),0))}
      }
      return worst;
    };
    if(clearance(first,second)<10){
      let best=-Infinity,bestCost=Infinity;
      for(let step=4;step<=12;step++)for(let shift=-30;shift<=30;shift+=5){
        const h=distance*step*.05,c1=[start[0]-direction*a.cx/alen*h+normal[0]*shift,start[1]-direction*a.cy/alen*h+normal[1]*shift],c2=[finish[0]+direction*outward[0]*h+normal[0]*shift,finish[1]+direction*outward[1]*h+normal[1]*shift],gap=clearance(c1,c2),cost=Math.abs(step-8)+Math.abs(shift)/5;
        if((gap>=10&&cost<bestCost)||(best<10&&gap>best)){first=c1;second=c2;best=gap;if(gap>=10)bestCost=cost}
      }
    }
  }
  const pts=[start,first,second,finish];
  pts.flat().forEach(v=>assertFinite(a.key+' -> '+b.key+' edge',v));
  const path=document.createElementNS(NS,'path');
  path.setAttribute('d',home?`M${start} L${finish}`:`M${start} C${first} ${second} ${finish}`);
  path.setAttribute('class','edge');svg.append(path);
  edges.push({v:a.key,c:b.key,fromId:a.key,toId:b.key,from:a.name,to:b.name,path,points:pts,type});
}
function packRing(items,start){
  if(!items.length)return {items:[],outer:0};
  const ordered=items.map(u=>({...u,target:assertFinite(u.node.key+' target',overviewRingLayout.mean(u.clusterIds,u.angles,A0,A1))})).sort((a,b)=>a.target-b.target);
  for(let radius=start;radius<100000;radius+=24){
    const placed=[];
    const angles=overviewRingLayout.project(ordered,radius,A0,A1);
    if(angles[0]<A0-.01||angles.at(-1)>A1+.01)continue;
    for(const [i,u] of ordered.entries()){
      const angle=angles[i];let r=radius,prev;
      for(const node of u.chain||[u.node]){
        const extent=overviewRingLayout.radial(node,angle);
        if(prev){assertFinite(u.node.key+' home cx',u.node.cx);assertFinite(u.node.key+' home cy',u.node.cy)}
        if(prev)r-=prev.extent+24+extent;
        Object.assign(node,polar(r,angle),{angle,radius:r,extent});
        if(prev)node.placement={home:u.node.key,homePosition:[u.node.cx,u.node.cy],ray:polar(1,angle),extent,radius:r};
        assertFinite(node.key+' placement radius',r);
        placed.push(node);prev=node;
      }
      Object.assign(u,{angle,radius});
    }
    const clash=placed.some((a,i)=>a.radius<a.extent||placed.slice(i+1).some(b=>Math.hypot(Math.max(0,Math.abs(a.cx-b.cx)-(a.w+b.w)/2),Math.max(0,Math.abs(a.cy-b.cy)-(a.h+b.h)/2))<12));
    if(!clash)return {items:ordered,radius,outer:Math.max(...placed.map(n=>n.radius+n.extent)),rows:1};
  }
  throw Error('Ring cannot fit '+ordered[0].node.key);
}
function placeVisions(pills,rect,radius){
  function solve(gap){
    const angles=[A0];
    for(let i=1;i<pills.length;i++){
      let angle=angles[i-1];const a=pills[i-1],b=pills[i],p=rect(angle,a);
      while(angle<A1+30){
        const q=rect(angle,b);
        if(Math.hypot(Math.max(0,Math.abs(p.cx-q.cx)-(a.w+b.w)/2),Math.max(0,Math.abs(p.cy-q.cy)-(a.h+b.h)/2))>=gap)break;
        angle+=.05;
      }
      angles.push(angle);
    }
    return angles;
  }
  let lo=0,hi=radius;
  for(let i=0;i<30;i++){const m=(lo+hi)/2;if(solve(m).at(-1)<=A1)lo=m;else hi=m}
  solve(lo).forEach((a,i)=>Object.assign(pills[i],rect(a,pills[i]),{radius,angle:a}));
}
function drawDebug(all,cx,cy){
  if(new URLSearchParams(location.search).get('debug')!=='1')return;
  const overlay=document.createElementNS(NS,'svg');overlay.classList.add('layout-debug');overlay.setAttribute('width',W);overlay.setAttribute('height',H);stage.append(overlay);
  const shape=(name,attrs)=>{const e=document.createElementNS(NS,name);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);overlay.append(e)};
  for(const r of new Set(all.map(n=>n.radius)))shape('circle',{cx,cy,r});
  for(const n of all){shape('line',{x1:cx,y1:cy,x2:n.x,y2:n.y});shape('rect',{x:n.x-n.w/2,y:n.y-n.h/2,width:n.w,height:n.h})}
}
function build(){stage.querySelectorAll('.map-node,.layout-debug').forEach(e=>e.remove());svg.replaceChildren();Object.keys(nodes).forEach(k=>delete nodes[k]);edges.length=0;const d=mapState.get(),barrier=id=>BARRIERS.find(b=>b.id===id)?.cluster,angles=Object.fromEntries(CLUSTERS.map((n,i)=>[CLUSTER_IDS[n],10+160*i/8]));const assets=d.showAssets?ASSETS.map(x=>({key:'asset:'+x.id,kind:'asset',item:x,name:x.name,el:comp('asset',x.name),clusterIds:x.barriers.map(barrier)})):[],solutions=d.showSolutions?SOLUTIONS.map(x=>({key:'solution:'+x.id,kind:'solution',item:x,name:x.name,el:comp('solution',x.name),clusterIds:x.barriers.map(barrier)})):[],actors=d.showSolutions?ACTORS.filter(a=>a.solutions.some(id=>solutions.some(s=>s.item.id===id))||void console.warn('Skipping actor without visible solution',a.id)).map(x=>({key:'actor:'+x.id,kind:'actor',item:x,name:x.name,el:comp('actor',x.name),clusterIds:(SOLUTIONS.find(s=>s.id===x.solutions[0])?.barriers||[]).map(barrier)})):[],clusters=CLUSTERS.map((name,i)=>({key:'c:'+name,kind:'cluster',name,el:comp('cluster',name),angle:10+160*i/8})),pills=VISIONS.map((name,i)=>{const n={key:'v:'+name,kind:'vision',name,el:comp('vision',name)};n.el.querySelector('.pill__badge').textContent=i+1;return n}),all=[...assets,...solutions,...actors,...clusters,...pills];measure(all);const units=solutions.map(s=>({node:s,chain:[s,...actors.filter(a=>a.item.solutions.find(id=>solutions.some(v=>v.item.id===id))===s.item.id)],clusterIds:s.clusterIds,angles,box:{w:s.w,h:s.h}})),ai=assets.map(node=>({node,clusterIds:node.clusterIds,angles,box:{w:node.w,h:node.h}})),sr=packRing(units,170),ar=packRing(ai,sr.items.length?sr.outer+180:170),cr=Math.max(500,Math.max(sr.outer,ar.outer)+(assets.length||solutions.length?400:190)),vr=cr+(assets.length||solutions.length?350:140);clusters.forEach(n=>Object.assign(n,polar(cr,n.angle),{radius:cr}));const rect=(a,n)=>{const q=a*Math.PI/180,u=-Math.cos(q),v=-Math.sin(q),o=Math.abs(u)*n.w/2+Math.abs(v)*n.h/2;return{cx:(vr+o)*u,cy:(vr+o)*v}},ps=pills;placeVisions(ps,rect,vr);all.forEach(n=>{assertFinite(n.key+' placement cx',n.cx);assertFinite(n.key+' placement cy',n.cy)});const minX=Math.min(...all.map(n=>n.cx-n.w/2)),maxX=Math.max(...all.map(n=>n.cx+n.w/2)),minY=Math.min(...all.map(n=>n.cy-n.h/2)),maxY=Math.max(...all.map(n=>n.cy+n.h/2));W=maxX-minX+80;H=maxY-minY+80;assertFinite('bounds W',W);assertFinite('bounds H',H);stage.style.width=W+'px';stage.style.height=H+'px';svg.setAttribute('viewBox',`0 0 ${W} ${H}`);all.forEach(n=>{n.x=n.cx-minX+40;n.y=n.cy-minY+40;mount(n);n.wrap.style.transform=`translate(${n.x}px,${n.y}px) translate(-50%,-50%)`;nodes[n.key]=n});LINKS.forEach(([v,c])=>edge(nodes['v:'+v],nodes['c:'+c],'vision'));assets.forEach(n=>[...new Set(n.clusterIds)].forEach(id=>edge(n,nodes['c:'+clusterNameForId(id)],'asset')));solutions.forEach(n=>[...new Set(n.clusterIds)].forEach(id=>edge(n,nodes['c:'+clusterNameForId(id)],'solution')));actors.forEach(a=>a.item.solutions.forEach(id=>{const s=nodes['solution:'+id];if(s)edge(a,s,'actor',true)}));drawDebug(all,40-minX,40-minY);window.overviewLayout={solutionRing:sr,assetRing:ar,clusterRadius:cr,outerRadius:vr};attachEdgeHover(svg,edges,nodes,{isNodePinned:()=>!!state.pinned,onHighlight:e=>{edges.forEach(f=>f.path.style.opacity=e===f?1:.18)},onClear:render});render();ready?overviewViewport.fit(true):(ready=true,overviewViewport.fit(false))}
function personaContext(){const byCluster=Object.fromEntries(CLUSTERS.map(name=>['c:'+name,{id:'c:'+name,related:[]}])),add=(cluster,id)=>byCluster['c:'+cluster]?.related.push(id);LINKS.forEach(([v,c])=>add(c,'v:'+v));ASSETS.forEach(x=>x.barriers.forEach(id=>add(BARRIERS.find(b=>b.id===id).cluster,'asset:'+x.id)));SOLUTIONS.forEach(x=>x.barriers.forEach(id=>add(BARRIERS.find(b=>b.id===id).cluster,'solution:'+x.id)));ACTORS.forEach(x=>{const s=SOLUTIONS.find(q=>q.id===x.solutions[0]);s?.barriers.forEach(id=>add(BARRIERS.find(b=>b.id===id).cluster,'actor:'+x.id))});return{id:'overview',kind:'overview',clusters:Object.values(byCluster),edges:edges.map((e,i)=>({id:i,fromId:e.fromId,toId:e.toId}))}}
function hoverFocus(key){if(!key)return null;const ids=new Set([key]),q=[key],depth=key.startsWith('actor:')?2:1;for(let d=0;d<depth;d++){const next=[];q.forEach(id=>edges.forEach(e=>{if(e.fromId===id||e.toId===id){const other=e.fromId===id?e.toId:e.fromId;if(!ids.has(other)){ids.add(other);next.push(other)}}}));q.splice(0,q.length,...next)}return ids}
function render(){const focus=getPersonaFocus(mapState.get().viewAs,personaContext()),hover=hoverFocus(state.hover)||(state.edgeHover&&new Set([state.edgeHover.fromId,state.edgeHover.toId]));stage.dataset.focus=mapState.get().viewAs;Object.values(nodes).forEach(n=>{const dim=hover?!hover.has(n.key):!!focus&&!focus.nodes.has(n.key);n.wrap.classList.toggle('persona-dim',dim);n.wrap.classList.toggle('hover-dim',dim&&!!hover)});edges.forEach((e,i)=>{const bright=hover?hover.has(e.fromId)&&hover.has(e.toId):!focus||focus.edges.has(i);e.path.classList.toggle('persona-dim',!bright);e.path.classList.toggle('persona-highlight',bright&&!!focus&&!hover);e.path.classList.toggle('hover-dim',!bright&&!!hover)})}function openCluster(name){const id=CLUSTER_IDS[name];window.mapTransition?mapTransition.open(id):location.hash='cluster-'+id}const overviewViewport=new CanvasViewport({root:viewport,stage,getContentSize:()=>({w:W,h:H}),padX:.9,padY:.9,isActive:()=>document.querySelector('#detail-layer').hidden}),fitToScreen=a=>overviewViewport.fit(a),zoomAt=(x,y,f)=>overviewViewport.zoomAt(x,y,f);window.overviewViewport=overviewViewport;overviewViewport.mount();window.mapView={getState:()=>({...overviewViewport.view}),setState:s=>overviewViewport.apply({...overviewViewport.view,...s}),fitToScreen,zoomAt};let layoutState=mapState.get();mapState.subscribe(next=>{const layoutChanged=next.showAssets!==layoutState.showAssets||next.showSolutions!==layoutState.showSolutions;layoutState=next;if(layoutChanged)setTimeout(build);else render();});document.fonts.ready.then(()=>{cache.clear();build()});document.fonts.addEventListener('loadingdone',()=>{cache.clear();build()});
document.querySelector('#map-controls').addEventListener('click',event=>{
  const action=event.target.closest('button')?.dataset.action;
  if(action==='fit')fitToScreen();
  else if(action)zoomAt(viewport.clientWidth/2,viewport.clientHeight/2,action==='zoom-in'?1.25:.8);
});
document.addEventListener('click',()=>{if(state.pinned){state.pinned=state.hover=null;render()}});
