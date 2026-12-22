function arrow(x,y,u,v,c=orange){
let a=Math.atan2(v-y,u-x);return line(x,y,u,v,c,3)+[-.5,.5].map(d=>line(u,v,u-11*Math.cos(a+d),v-11*Math.sin(a+d),c,3)).join('')}
tabs('qTabs','边交点 切线约束 最小二乘',i=>{
let s=poly('110,30 410,30 410,290 110,290',gray)+line(110,217,327,217,gray,4)+line(327,217,327,30,gray,4)
if(i)s+=line(55,217,468,217,blue,2,'6 4')+line(327,6,327,315,blue,2,'6 4')+arrow(110,217,110,143,blue)+arrow(327,30,251,30,blue)
s+=dot(110,217,7)+dot(327,30,7)+label(80,242,'s₁')+label(352,23,'s₂')
if(i===2)s+=dot(327,217,9,orange)+label(346,250,'x*',orange,22)
showSvg('qFig',s,320);$('qDesc').textContent=['蓝点是两条变号边与曲面的交点。灰色折线表示想恢复的真实轮廓。','沿法向得到两个方向约束。二维切线对应三维的切平面。','两条切线的交点同时令两项残差为零。一般数据不能精确相交时，取平方和最小的解。'][i]},2)
tabs('cornerTabs','表面采样 最近点分区 求建网顶点',i=>{
let p=[[96,186],[301,166],[378,61]],v=[[96,210],[350,210],[350,61]]
let s=line(43,210,350,210,gray,2)+line(350,210,350,20,gray,2)
function sq(a,b){return (a[0]-b[0])**2+(a[1]-b[1])**2}
if(i===1)for(let j=0;j<3;j++){
let a=p[j],b=p[(j+1)%3],c=p[(j+2)%3],u=(a[0]+b[0])/2,w=(a[1]+b[1])/2,dx=b[1]-a[1],dy=a[0]-b[0],pts=[]
for(let t=-500;t<=500;t++){let q=[u+t*dx/200,w+t*dy/200];if(q[0]>15&&q[0]<505&&q[1]>4&&q[1]<250&&sq(q,a)<=sq(q,c))pts.push(q)}
if(pts.length)s+=line(...pts[0],...pts.at(-1),gray,2,'6 4')}
function sample(x,y){let a=p.map(t=>sq(t,[x,y]));s+=dot(x,y,4,i===1&&a[1]!==Math.min(...a)?gray:blue)}
for(let x=48;x<349;x+=14)sample(x,210)
for(let y=20;y<209;y+=14)sample(350,y)
if(i===2)s+=line(...v[0],...v[1],orange,4)+line(...v[1],...v[2],orange,4)
if(i===1)p.forEach(([x,y],k)=>s+=dot(x,y,7,ink)+label(x-20,y-12,'p'+['₁','₂','₃'][k]))
if(i===2)v.forEach(([x,y],k)=>s+=dot(x,y,8,orange)+label(x+(k?30:-3),y+(k===2?0:26),'v'+['₁','₂','₃'][k]+'*',orange,20))
showSvg('corner',s,265);$('cornerText').textContent=['蓝点是从目标网格三角面上采样的监督数据，图中用理想无噪声截面表示。SDF 格点则分布在空间中。','深色点是代表点，可偏离曲面。虚线是相邻代表点的中垂线在最近区域内的部分。蓝色样本归 p₂，其余为灰色。','只显示三个橙色建网顶点。两端为平坦分区的近点解，中间由两条切线确定。橙线示意最后的截面，实际连面还要经过四面体剖分和图割。'][i]},1)
function bind(ids,fn){ids.split(' ').forEach(id=>$(id).oninput=fn);fn()}
bind('depth',()=>{let l=+$('depth').value,r=2*l+2,s=''
for(let i=0;i<12;i++)for(let j=0;j<12;j++){let d=Math.max(Math.abs(i-5.5),Math.abs(j-5.5));s+=dot(139+i*22,12+j*22,5,d<1?orange:d<l+1?blue:'#dce3ef')}
showSvg('field',s,270);$('depthN').textContent=l;$('fieldValue').innerHTML='理论范围 '+r+'³ 个格点<b>输出始终为 128 维</b>'})
bind('dp dv',()=>{let p=+$('dp').value,v=p+ +$('dv').value
$('pVal').innerHTML='p₁ₓ<b>'+(.2+p*.001).toFixed(3)+'</b>';$('vVal').innerHTML='v₁ₓ*<b>'+(.2+v*.001).toFixed(3)+'</b>'
showSvg('offsetPlot',[0,p,v].map((a,i)=>label(27,26+i*33,['g','p₁','v₁*'][i])+line(55,20+33*i,490,20+33*i)+dot(270+a*10,20+i*33,7,[ink,blue,orange][i])).join(''),110)})
bind('residual',()=>{let r=+$('residual').value,y=121-91*r
showSvg('gradFig',line(40,121,480,121,blue,3)+arrow(100,121,100,29,blue)+label(125,35,'n')+label(385,150,'目标切平面')+line(258,y,258,121,gray,2,'4 4')+(r?arrow(258,y,258,121):'')+dot(258,y,7,orange)+label(292,y+5,'v*',orange),235)
$('gradVal').innerHTML='r = '+r.toFixed(2)+'　 r² = '+(r*r).toFixed(4)+'<b>法向梯度 '+(2*r).toFixed(2)+'</b>'})
tabs('seedTabs','内部种子 外部种子 判断冲突',i=>{
let h=i===0?[-1.73,-1,-1,-1]:i===1?[1.73,1,1,1]:[-1.73,-.34,-.34,-.34],g=i===0?[-.87,-1.5,-1.5,-1.5]:i===1?[.87,1.5,1.5,1.5]:[-.87,.51,.51,.51]
let f=x=>262+x*127
let tet=poly('98,95 21,164 207,147',gray)+poly('98,95 110,10 207,147',blue)+line(21,164,110,10,gray)+label(86,94,'1')+label(211,168,'2')+label(15,187,'3')+label(91,19,'4')

tet+=line(98,95,142,131,ink,1,'3 3')+dot(120,113,5,orange)+label(133,105,'G',orange)+dot(142,131,5,blue)+label(156,129,'C',blue)
showSvg('seedFig',tet+'<g transform="translate(223 32) scale(.57)">'+line(25,109,488,109)+arrow(262,109,497,109,blue)+line(262,10,262,191,ink,3)+label(262,213,'顶点 2 的切平面',ink,26)+label(66,28,'负侧',ink,26)+label(430,28,'正侧 +n₂',blue,26)+[h[1],g[1]].map((x,k)=>dot(f(x),109,7,k?orange:blue)+label(f(x),k?146:86,k?'G':'C',k?orange:blue,22 )).join('')+'</g>',196)
$('seedVals').innerHTML=[h,g].map((row,k)=>'<div class=node><b>'+['C','G'][k]+'</b>'+row.map(x=>'<span>'+x.toFixed(2)+'</span>').join('')+'</div>').join('')
$('seedMsg').textContent=['四列分别对应四个顶点。两行均为负，保留内部种子。','四个法向反向后，两行均为正，保留外部种子。','外心均在负侧，重心平均约 +0.17。撤销初判，交给后续规则或图割。'][i]+' 数值取自直角四面体示例，已四舍五入。'},2)
bind('qCost angle',()=>{let a=+$('angle').value,q=+$('qCost').value/10000,b=4096*q,t=(a*Math.PI/90)**2
showSvg('scoreFig',poly('105,170 260,25 415,170',blue)+[[105,170],[260,25],[415,170]].map(([x,y],i)=>dot(x,y,6)+label(x,y+(i===1?-9:23),'Q'+['₁','₂','₃'][i])).join('')+label(260,136,'3 × 2 次评价'),200)
$('scoreVal').innerHTML='64² × '+q.toFixed(4)+' + '+t.toFixed(3)+'<b>'+ (b+t).toFixed(3)+'</b>'
$('scoreRev').textContent='三个夹角各 '+a+'°。法向翻转时，各夹角变为 '+(180-a)+'°，反向代价为 '+(b+((180-a)*Math.PI/90)**2).toFixed(3)+'。示例独立调节两项。'})
bind('bridge',()=>{let w=+$('bridge').value,edges=[[0,1,7],[0,2,1],[1,2,w],[1,3,2],[2,3,6]],pos=[[52,128],[260,38],[260,218],[468,128]],cases=[[1,0,0,0],[1,1,0,0],[1,0,1,0],[1,1,1,0]]
let costs=cases.map(r=>edges.reduce((z,[a,b,c])=>z+(r[a]!==r[b]?c:0),0)),m=Math.min(...costs),r=cases[costs.indexOf(m)]
showSvg('graphFig',edges.map(([a,b,c])=>{let [x,y]=pos[a],[u,v]=pos[b],col=r[a]!==r[b]?orange:gray;return line(x,y,u,v,col,4)+dot((x+u)/2,(y+v)/2,15,'white')+label((x+u)/2,(y+v)/2+6,c,col,20)}).join('')+pos.map(([x,y],i)=>dot(x,y,23,r[i]?blue:gray)+label(x,y+6,['s','A','B','t'][i],'white')).join(''),253)
$('choices').innerHTML=cases.map((z,i)=>'<div style="display:flex;justify-content:space-between;color:'+(costs[i]===m?blue:ink)+'"><span>A '+(z[1]?'内':'外')+'　B '+(z[2]?'内':'外')+'</span><span>'+edges.filter(([a,b])=>z[a]!==z[b]).map(e=>e[2]).join(' + ')+' = '+costs[i]+'</span></div>').join('')
$('graphNote').textContent='演示采用双向等容量，每条橙边只计一次。最小代价 '+m+'，蓝色为源侧。'+(costs.filter(x=>x===m).length>1?'并列时画出第一组。':'')})
tabs('topTabs','普通边 非流形边 缺面',i=>{
let s='',r=i===1?[1,0,1,0]:[1,1,0,0],p=[[260,18],[420,155],[260,292],[100,155]]
for(let k=0;k<4;k++){let a=p[k],b=p[(k+1)%4];s+=poly('260,155 '+a.join(',')+' '+b.join(','),r[k]?blue:gray)+label((a[0]+b[0]+260)/3,(a[1]+b[1]+155)/3+6,r[k]?'内':'外')}
p.forEach(([x,y],k)=>{if(r[k]!==r[(k+3)%4])s+=line(260,155,x,y,orange,5,i===2&&k===0?'4 9':'')})
showSvg('topFig',s+dot(260,155,6,ink),307)
$('topText').textContent=['垂直于公共边作截面，中心点代表这条边。内外切换两次，恰好有两个橙色三角面相接。','内外标签交替，四张面共用同一条边。这里没有裂缝，却不满足二维流形条件。','主动删除一张分界面（虚线），只剩一张面使用这条边，形成开放边界。'][i]})

