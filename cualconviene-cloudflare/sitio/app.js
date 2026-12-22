const S={
deuda:{t:"Pagar deudas o invertir",f:[["d","Deuda actual",10000],["td","Interés anual de la deuda (%)",25],["m","Cuota mensual actual",300],["e","Dinero extra por mes",200],["ti","Rendimiento anual neto esperado (%)",7],["a","Años a comparar",5]]},
casa:{t:"Alquilar o comprar",f:[["p","Precio de la vivienda",150000],["en","Entrega inicial (%)",20],["th","Interés anual del préstamo (%)",7],["pl","Plazo del préstamo (años)",25],["al","Alquiler mensual",700],["sa","Suba anual del alquiler (%)",3],["va","Suba anual de la vivienda (%)",3],["mt","Mantenimiento e impuestos (% anual)",1.5],["cc","Gastos de compra (%)",5],["cv","Gastos de venta (%)",4],["ti","Rendimiento anual neto de inversión (%)",6],["a","Años que te quedarías",10]]},
cuotas:{t:"Contado o cuotas",f:[["c","Precio al contado",900],["q","Valor de cada cuota",90],["n","Cantidad de cuotas",12],["ti","Rendimiento anual de tu dinero (%)",5]]}};
const $=i=>document.getElementById(i),mes=x=>Math.pow(1+x/100,1/12)-1,fmt=x=>Math.round(x).toLocaleString("es");

function deuda(x){
 const rd=mes(x.td),ri=mes(x.ti);
 const run=pagar=>{let d=x.d,i=0;for(let k=0;k<x.a*12;k++){d*=1+rd;const pago=Math.min(d,x.m+(pagar?x.e:0));d-=pago;i=i*(1+ri)+x.m+x.e-pago}return i-d};
 return [["Adelantar la deuda",run(true)],["Invertir el extra",run(false)],"Patrimonio neto al final"];
}
function casa(x){
 const r=mes(x.th),ri=mes(x.ti),N=x.pl*12,L=x.p*(1-x.en/100),c=r?L*r/(1-Math.pow(1+r,-N)):L/N;
 let s=L,h=x.p,al=x.al,ib=0,ia=x.p*(x.en+x.cc)/100;
 for(let k=0;k<x.a*12;k++){
  let pago=0;if(k<N){pago=Math.min(c,s*(1+r));s=s*(1+r)-pago}
  const dueño=pago+h*x.mt/1200,dif=dueño-al;
  ib=ib*(1+ri)+Math.max(-dif,0);ia=ia*(1+ri)+Math.max(dif,0);
  h*=1+mes(x.va);if(k%12==11)al*=1+x.sa/100;
 }
 return [["Comprar",h*(1-x.cv/100)-Math.max(s,0)+ib],["Alquilar e invertir",ia],"Patrimonio neto al final"];
}
function cuotas(x){
 const i=mes(x.ti),vp=i?x.q*(1-Math.pow(1+i,-x.n))/i:x.q*x.n;
 return [["Contado",x.c],["Cuotas (valor de hoy)",vp],"Costo de cada opción: gana el menor"];
}
function calc(){
 const x={};let ok=true;
 S[cur].f.forEach(([k])=>{const v=$(k).value;x[k]=+v;if(v===""||x[k]<0)ok=false});
 if(("a"in x&&(x.a<1||x.a>50))||("pl"in x&&x.pl<1)||("n"in x&&x.n<1))ok=false;
 if(!ok){$("v").textContent="Completá todos los campos con valores positivos (hasta 50 años).";$("r").innerHTML="";return}
 const [a,b,nota]={deuda,casa,cuotas}[cur](x),menor=cur=="cuotas";
 const g=(a[1]>b[1])!=menor?a:b,dif=Math.abs(a[1]-b[1]);
 const rm=cur=="deuda"&&x.d*mes(x.td)>=x.m;
 $("v").textContent=dif<1?"Las dos opciones dan prácticamente lo mismo.":`Con estos supuestos conviene: ${g[0].toLowerCase()}. Diferencia: ${fmt(dif)}.`;
 if(rm)$("v").textContent+=" Atención: tu cuota actual no cubre los intereses de la deuda.";
 const max=Math.max(Math.abs(a[1]),Math.abs(b[1]))||1;
 $("r").innerHTML=`<small>${nota}</small>`+[a,b].map(o=>`<div>${o[0]}: <b>${fmt(o[1])}</b></div><div class="bar" style="width:${Math.abs(o[1])/max*100}%"></div>`).join("");
}
let cur=document.body.dataset.s;
const q=new URLSearchParams(location.hash.slice(1));
$("f").innerHTML=S[cur].f.map(([k,n,d])=>`<label>${n}<input id="${k}" type="number" min="0" step="any" value="${d}"></label>`).join("");
S[cur].f.forEach(([k])=>{if(q.has(k))$(k).value=q.get(k)});
$("f").oninput=calc;calc();
$("share").onclick=async()=>{
 const p=new URLSearchParams();S[cur].f.forEach(([k])=>p.set(k,$(k).value));location.hash=p;
 try{await navigator.clipboard.writeText(location.href);$("share").textContent="Enlace copiado"}catch{$("share").textContent="Copialo desde la barra de direcciones"}
};
