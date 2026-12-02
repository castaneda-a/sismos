// Optimización local para la malla de siete sitios por tesela.
self.onmessage = ({data}) => {
  try { self.postMessage({result: optimizar(data)}); }
  catch (error) { self.postMessage({error:String(error)}); }
};
function optimizar({k, filas, pob, area, n, pasos, semilla, t0, tf}) {
  const inc=Array.from({length:n},()=>[]);
  filas.forEach((fila,h)=>fila.forEach((j,b)=>inc[j].push([h,1<<b])));
  const total=pob.reduce((a,b)=>a+b,0);
  function evaluar(ids) {
    const m=new Uint8Array(filas.length);
    for(const j of ids) for(const [h,b] of inc[j]) m[h]|=b;
    const fr=Array.from(m,b=>area[b]);
    return {ids,fr,total:fr.reduce((v,f,h)=>v+pob[h]*f,0),m};
  }
  function greedy(){
    const ids=[], ganancias=[], usado=new Uint8Array(n), m=new Uint8Array(filas.length);
    const g=new Float64Array(n);
    function actualizar(j){
      let v=0;for(const [h,b] of inc[j])v+=pob[h]*(area[m[h]|b]-area[m[h]]);
      g[j]=v;
    }
    for(let j=0;j<n;j++)actualizar(j);
    while(ids.length<k){
      let mejor=-1;
      for(let j=0;j<n;j++)if(!usado[j]&&(mejor<0||g[j]>g[mejor]))mejor=j;
      if(g[mejor]<=0)break;
      ids.push(mejor);ganancias.push(g[mejor]);usado[mejor]=1;
      for(const [h,b] of inc[mejor])m[h]|=b;
      for(const [h] of inc[mejor])for(const j of filas[h])if(!usado[j])actualizar(j);
    }
    return {...evaluar(ids),ganancias};
  }
  function recocido(inicio){
    // Generador reproducible del navegador (Mulberry32).
    let estado=semilla>>>0;
    function azar(){
      estado=(estado+0x6D2B79F5)>>>0;
      let z=Math.imul(estado^(estado>>>15),1|estado);
      z=(z+Math.imul(z^(z>>>7),61|z))^z;
      return ((z^(z>>>14))>>>0)/4294967296;
    }
    const pool=Array.from({length:n},(_,i)=>i);
    if(!inicio)for(let i=0;i<k;i++){const j=i+Math.floor(azar()*(n-i));[pool[i],pool[j]]=[pool[j],pool[i]];}
    const activos=inicio?inicio.slice():pool.slice(0,k), ocupados=new Set(activos);
    const libres=pool.filter(j=>!ocupados.has(j));
    while(activos.length<k)activos.push(libres.pop());
    const base=evaluar(activos), m=base.m;
    let actual=base.total,record=actual,mejores=activos.slice();
    for(let t=0;t<pasos&&record<total-1e-8;t++){
      const i=Math.floor(azar()*k),j=Math.floor(azar()*libres.length);
      const sale=activos[i],entra=libres[j], cambios=new Map();
      for(const [h,b] of inc[sale])cambios.set(h,m[h]&~b);
      for(const [h,b] of inc[entra])cambios.set(h,(cambios.get(h)??m[h])|b);
      let delta=0;for(const [h,b] of cambios)delta+=pob[h]*(area[b]-area[m[h]]);
      const temp=t0*Math.pow(tf/t0,t/(pasos-1));
      if(delta>=0||azar()<Math.exp(delta/temp)){
        activos[i]=entra;libres[j]=sale;actual+=delta;
        for(const [h,b] of cambios)m[h]=b;
        if(actual>record){record=actual;mejores=activos.slice();}
      }
    }
    return evaluar(mejores.sort((a,b)=>a-b));
  }
  const g=greedy();
  return {'Recocido desde azar':recocido(null),'Greedy':g,'Recocido desde greedy':recocido(g.ids)};
}
