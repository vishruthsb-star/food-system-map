/* Representational network dataset derived from Challenge Cluster Posters Final. */
const CLUSTER_META=[
 ['coordination-trust-shared-capacity','Coordination, Trust & Shared Capacity',1,['Limited Data Sharing','Disconnected Actors','Competing Missions','Fragmented Funding']],
 ['policy-support','Policy Support',2,['Unstable Public Support','Large Farm Bias','Fragmented Departments','Inconsistent Zoning']],
 ['fit-for-purpose-funding','Fit-for-Purpose Funding',3,['Short Grant Cycles','Inflexible Grant Rules','Lengthy Applications','Unstable Nonprofit Funding']],
 ['secure-land-access','Secure Land Access',4,['Insecure Land Tenure','High Upfront Costs','Poor Urban Soils','Limited Agricultural Zoning']],
 ['small-farm-viability','Small Farm Viability',5,['High Input Costs','Limited Staff Capacity','Operational Complexity','Farm Disruptions']],
 ['the-missing-middle','The Missing Middle',6,['Limited Cold Storage','Limited Aggregation','External Suppliers','Weak Retail Access']],
 ['community-food-access-health','Community Food Access & Health',7,['Unequal Food Access','Limited Healthy Retail','High Food Costs','Transport Barriers']],
 ['consumer-education-engagement','Consumer Education & Engagement',8,['Limited Food Knowledge','Weak Local Food Demand','Misinformation','Limited Cooking Skills']],
 ['building-capacity-self-sufficiency','Building Capacity for Self-Sufficiency',9,['Limited Growing Space','Limited Skills Access','Unequal Resources','Fragmented Community Support']]
];
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const BARRIERS=CLUSTER_META.flatMap(([cluster,,page,names])=>names.map((name,loopOrder)=>({id:`barrier-${cluster}-${loopOrder+1}`,cluster,name,desc:`${name} makes local food work harder.`,source:[page],invented:false,loopOrder:loopOrder+1})));
const bid=(cluster,n)=>`barrier-${cluster}-${n}`;
const ASSETS=[
 ['Farmer Peer Networks','Farmers share practical support and referrals.','coordination-trust-shared-capacity',1,1],['Food Well Alliance','A regional organization supporting local food work.','coordination-trust-shared-capacity',2,1],
 ['Local Government Support','City staff and public partners support food work.','policy-support',1,2],['Climate Resilient ATL','Atlanta plan connecting climate and food resilience.','policy-support',3,2],
 ['Georgia Organics','Georgia nonprofit supporting growers and food systems.','fit-for-purpose-funding',1,3],['USDA Farm Service Agency','Federal agency providing farm programs and support.','fit-for-purpose-funding',2,3],
 ['AgLanta Grows-A-Lot','City program connecting growers to land.','secure-land-access',1,4],['Georgia FarmLink','Program connecting farmers and landowners.','secure-land-access',4,4],
 ['HABESHA Training','Farmer training and mentorship program.','small-farm-viability',2,5],['Food Well Alliance Grants','Grants supporting farms and gardens.','small-farm-viability',4,5],
 ['Common Market','Distributor connecting local farms and buyers.','the-missing-middle',1,6],['Food Hubs','Shared facilities for aggregation and storage.','the-missing-middle',2,6],
 ['Food Access Programs','Programs helping residents obtain healthy food.','community-food-access-health',1,7],['Community Gardens','Shared places for residents to grow food.','community-food-access-health',4,7],
 ['Food Literacy Partners','Groups teaching cooking and food skills.','consumer-education-engagement',1,8],['Local Farmers Markets','Markets connecting residents with growers.','consumer-education-engagement',2,8],
 ['Global Growers','Atlanta organization supporting refugee farmers.','building-capacity-self-sufficiency',1,9],['Urban Agriculture Network','Local partners supporting community growers.','building-capacity-self-sufficiency',3,9]
].map(([name,desc,cluster,n,page],i)=>({id:`asset-${slug(name)}-${i+1}`,name,desc,barriers:[bid(cluster,n)],source:[page],invented:name.includes('Programs')||name.includes('Partners')||name.includes('Network')}));
// Cross-cluster assets: shared needs are explicit in the posters' system framing.
ASSETS[1].barriers=[bid('secure-land-access',1),bid('community-food-access-health',1)]; ASSETS[1].invented=true;
ASSETS[7].barriers.push(bid('policy-support',1)); ASSETS[7].invented=true;
ASSETS[10].barriers.push(bid('community-food-access-health',2)); ASSETS[16].barriers.push(bid('secure-land-access',3));
const SOLUTIONS=[
 ['Shared Food Strategy','Create a coordinated citywide food strategy.','coordination-trust-shared-capacity',1,1],['Data Sharing Map','Map food flow and service coverage.','coordination-trust-shared-capacity',2,1],
 ['Unified Food Strategy','Create one city food strategy.','policy-support',1,2],['Grower Advisory Council','Give growers standing policy input.','policy-support',4,2],
 ['Multi-Year Local Funding','Fund growers and food groups over time.','fit-for-purpose-funding',1,3],['Flexible Farm Funding','Support operating costs for small growers.','fit-for-purpose-funding',2,3],
 ['Land Tenure Pathways','Expand secure land ownership and leases.','secure-land-access',1,4],['Conservation Easements','Protect agricultural land through land trusts.','secure-land-access',4,4],
 ['Shared Farm Services','Pool equipment and farm services.','small-farm-viability',1,5],['Farm Risk Planning','Expand safety nets for diversified farms.','small-farm-viability',4,5],
 ['Shared Cold Storage','Build shared storage and processing space.','the-missing-middle',1,6],['Anchor Procurement','Commit schools and hospitals to local buying.','the-missing-middle',4,6],
 ['Healthy Food Access','Increase affordable healthy food options.','community-food-access-health',1,7],['Mobile Market Routes','Bring food markets to underserved areas.','community-food-access-health',4,7],
 ['Food Skills Workshops','Teach cooking and local food knowledge.','consumer-education-engagement',1,8],['Local Food Campaigns','Build demand for local food.','consumer-education-engagement',2,8],
 ['Community Growing Support','Pay growers for public ecosystem services.','building-capacity-self-sufficiency',1,9],['Grower Training Hubs','Expand practical growing and business skills.','building-capacity-self-sufficiency',2,9]
].map(([name,desc,cluster,n,page],i)=>({id:`solution-${slug(name)}-${i+1}`,name,desc,barriers:[bid(cluster,n)],source:[page],invented:!['Unified Food Strategy','Shared Food Strategy','Data Sharing Map','Multi-Year Local Funding','Flexible Farm Funding','Land Tenure Pathways','Conservation Easements','Shared Farm Services','Farm Risk Planning','Shared Cold Storage','Anchor Procurement'].includes(name)}));
SOLUTIONS[1].barriers.push(bid('policy-support',1)); SOLUTIONS[1].invented=true;
SOLUTIONS[5].barriers.push(bid('small-farm-viability',1)); SOLUTIONS[10].barriers.push(bid('community-food-access-health',2)); SOLUTIONS[16].barriers.push(bid('secure-land-access',3));
const ACTORS=SOLUTIONS.map((solution,i)=>{const names=['Food Well Alliance','Atlanta Regional Commission','City of Atlanta','Georgia Organics','Invest Atlanta','USDA Farm Service Agency','AgLanta','The Conservation Fund','Georgia Organics','Food Well Alliance','Common Market','Atlanta Public Schools','Food Well Alliance','Community Food Advocates','Georgia Organics','Atlanta Farmers Markets','Global Growers','HABESHA'];const name=names[i];return{id:`actor-${slug(name)}-${i+1}`,name,desc:`${name} can support this proposed solution.`,kind:i%3===1?'programme':'organisation',solutions:[solution.id],source:solution.source,invented:!['Food Well Alliance','Atlanta Regional Commission','City of Atlanta','Georgia Organics','Invest Atlanta','USDA Farm Service Agency','AgLanta','The Conservation Fund','Common Market','Atlanta Public Schools','Global Growers','HABESHA'].includes(name)}});
function clusterLinks(type){const collection=type==='assets'?ASSETS:SOLUTIONS,links=new Map();collection.forEach(node=>node.barriers.forEach(id=>{const barrier=BARRIERS.find(b=>b.id===id),key=`${node.id}:${barrier.cluster}`,old=links.get(key);links.set(key,{nodeId:node.id,clusterId:barrier.cluster,weight:(old?.weight||0)+1})}));return [...links.values()]}
function actorLinks(){return ACTORS.flatMap(actor=>actor.solutions.map(solutionId=>({actorId:actor.id,solutionId})))}
