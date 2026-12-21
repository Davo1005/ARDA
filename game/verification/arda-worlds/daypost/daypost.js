'use strict';
const get = id => document.getElementById(id);
const steps = [
  ['letter','Նամակը','Ժամը մեկի բացվածքն ու ծրարի նշանն այժմ միասին են երևում։'],
  ['clear','Պատասխանը','Կանաչ կնիքը հաստատում է, որ նամակը հասել է։ Ռադիոն կրկին ամբողջությամբ երևում է։'],
  ['lane','Ձյան արահետը','Ոսկեգույն եռանկյունիներին հետևիր մինչև հայելիները։'],
  ['wax','Հայելիները','Փնտրիր ծրարի կարմիր կնիքը երեք հայելիներից մեկի վրա։'],
  ['loose','Կողքի հայելին','Կողքի երկուսի վրա միայն նշագծեր են։ Վերադարձիր միջինին։'],
  ['sweep','ԱԲ-ի սենսորը','Երեք շողերը միանում են սենսորի դիմաց։'],
  ['chart','Աստղային թվատախտակը','Երկու բաց գույնի նշիչները ցույց են տալիս՝ ուր ուղղել լույսը։'],
  ['sent','Լույսի շողը','Շողն անցնում է բացվածքով։ Բացիր «Պատասխանը»՝ ստացականը տեսնելու համար։']
];
for(let hour=1;hour<=12;hour++){
  steps.push(['aim'+hour,'Հայելին · ժամը '+hour,'Ամեն շրջադարձ հայելին մեկ ժամով առաջ է տանում։']);
  if(hour!==1) steps.push(['miss'+hour,'Փակ ուղի · ժամը '+hour,'Եզրն արգելափակեց շողը։ Նայիր աստղային թվատախտակին ու նորից փորձիր։']);
}
const selector=get('step');
for(const [id,label] of steps)selector.add(new Option(label,id));
let narrow=matchMedia('(max-width:760px)').matches;
function render(){
  const i=selector.selectedIndex;
  const [code,title,hint]=steps[i];
  const screen=narrow?320:1120;
  get('desktop').setAttribute('aria-pressed',String(!narrow));
  get('touch').setAttribute('aria-pressed',String(narrow));
  get('photos').classList.toggle('narrow',narrow);
  get('hint').textContent=hint;
  get('number').textContent=String(i+1).padStart(2,'0')+' / '+steps.length;
  get('oldZoom').textContent='2×';
  get('newZoom').textContent=code==='letter'||code==='clear'?'1×':'2×';
  for(const [link,img,tag,label] of [['old','prior','before','Մինչև'],['now','current','after','Հետո']]){
    const path='photos/'+tag+'-sunletter-'+screen+'-'+code+'.jpg';
    get(link).href=path;
    get(img).alt=title+' · '+label+' · '+screen;
    get(img).src=path;
  }
}
function move(delta){
  selector.selectedIndex=(selector.selectedIndex+delta+steps.length)%steps.length;
  render();
}
get('previous').onclick=()=>move(-1);
get('next').onclick=()=>move(1);
get('touch').onclick=()=>{narrow=true;render()};
get('desktop').onclick=()=>{narrow=false;render()};
selector.onchange=render;
render();
