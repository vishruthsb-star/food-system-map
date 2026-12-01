/* Shared dock state. Toggle values belong only to the current page visit. */
window.mapState=(()=>{
 const defaults={overview:{showAssets:false,showSolutions:false},detail:{showAssets:true,showSolutions:true}},query=new URLSearchParams(location.search),initialPage=/^#cluster-/.test(location.hash)?'detail':'overview';
 const deep=page=>page==='detail'?{showAssets:query.get('d_assets')!=='0',showSolutions:query.get('d_solutions')!=='0'}:{showAssets:query.get('assets')==='1',showSolutions:query.get('solutions')==='1'};
 let value={viewAs:query.get('as')||'normal',...deep(initialPage),page:initialPage};const listeners=new Set(),emit=()=>listeners.forEach(fn=>fn({...value}));
 const clean=()=>{const url=new URL(location.href),q=url.searchParams;['assets','solutions','d_assets','d_solutions'].forEach(k=>q.delete(k));history.replaceState(null,'',url.pathname+(q.toString()?`?${q}`:'')+url.hash)};
 const syncPersona=()=>{const url=new URL(location.href),q=url.searchParams;if(value.viewAs==='normal')q.delete('as');else q.set('as',value.viewAs);history.replaceState(null,'',url.pathname+(q.toString()?`?${q}`:'')+url.hash)};
 return{get:()=>({...value}),set:patch=>{value={...value,...patch};if('viewAs'in patch)syncPersona();emit()},applyPageDefaults:(page,{initialLoad=false}={})=>{value={...value,...(initialLoad?deep(page):defaults[page]),page};if(!initialLoad)clean();emit()},subscribe:fn=>{listeners.add(fn);return()=>listeners.delete(fn)}};
})();
