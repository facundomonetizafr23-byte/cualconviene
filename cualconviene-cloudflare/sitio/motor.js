const $=i=>document.getElementById(i),fmt=n=>Math.round(n).toLocaleString("es"),mes=t=>Math.pow(1+t/100,1/12)-1;
const q=new URLSearchParams(location.hash.slice(1));
$("f").innerHTML=SIM.campos.map(([k,n,d])=>`<label>${n}<input id="${k}" type="number" min="0" step="any" value="${d}"></label>`).join("");
SIM.campos.forEach(([k])=>{if(q.has(k))$(k).value=q.get(k)});
function calc(){
 const x={};let ok=true;
 SIM.campos.forEach(([k])=>{const v=$(k).value;x[k]=+v;if(v===""||!(x[k]>=0))ok=false});
 const res=ok&&calcular(x);
 if(!res){$("v").textContent="Revisá los datos: hay un campo vacío o fuera de rango.";$("r").innerHTML="";return}
 const [texto,filas]=res,max=Math.max(...filas.map(f=>f[1]))||1;
 $("v").textContent=texto;
 $("r").innerHTML=filas.map(([n,v])=>`<div>${n}: <b>${fmt(v)}</b></div><div class="bar" style="width:${v/max*100}%"></div>`).join("");
}
$("f").oninput=calc;calc();
$("share").onclick=async()=>{
 const p=new URLSearchParams();SIM.campos.forEach(([k])=>p.set(k,$(k).value));location.hash=p;
 try{await navigator.clipboard.writeText(location.href);$("share").textContent="Enlace copiado"}catch{$("share").textContent="Copialo desde la barra de direcciones"}
};
