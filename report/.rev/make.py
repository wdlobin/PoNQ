from pathlib import Path
import re,html,base64
def read(f):return Path(f).read_text(encoding='utf-8-sig')
def eq(m):
 i=int(m[1]);svg=read('f%02d.svg'%i).replace('<g id=','<g fill="#132956" id=',1)
 w=float(re.search("width='([0-9.]+)pt",svg)[1])
 return '<img class="eq" alt="'+html.escape(read('eq.txt').splitlines()[i-1])+'" style="width:%.3fem" src="data:image/svg+xml;base64,'% (w*.128)+base64.b64encode(svg.encode()).decode()+'">'
s=read('base.html')
sections=re.findall('<section.*?</section>',s,re.S)
assert len(sections)==10
new=[]
for chunk in read('pages.txt').strip().split('\n#\n'):
 left,right=chunk.split('\n|');h,body=left.split('\n',1);title,sub=h.split('|');r,stuff=right.split('\n',1)
 body=''.join(x if x.startswith('@') else '<p>'+x+'</p>' for x in body.splitlines())
 new.append(re.sub('@([0-9]+)@',eq,f'<section class="theory extra"><div><small>{title}</small><h2>{sub}</h2>{body}</div><div class=panel><h3>{r}</h3>{stuff}</div></section>'))
order=[0,new[0],1,2,3,4,new[1],5,new[2],6,new[3],new[4],new[5],new[6],7,new[7],8,9]
for k in range(10):
 i=order.index(k);a=next((j+1 for j in range(i-1,-1,-1) if type(order[j])==int),0)
 s=s.replace(sections[k],'\n'.join(order[a:i]+[sections[k]]))
idx=iter(range(1,19))
s=re.sub(r'<small>(?:\d\d　/　)?',lambda m:'<small>%02d　/　'%next(idx),s)
def splice(a,b,c):
 global s
 i=s.index(a);j=s.index(b,i);s=s[:i]+c+s[j:]
splice('const groups=', 'for(const [name',"""const groups=[['概览',0],['几何基础',1,2,3,4],['PoNQ 表示',5,6,7,8,9,10],['表面提取',11,12,13,14,15],['实验结果',16,17]]
const titles=['研究概览','DC 与 QEF','切平面距离','QEM 矩阵','平面、棱线与角点','代表点与建网顶点','卷积与感受野','共享编码与五项输出','残差解码与位置','六项监督损失','反向传播与更新','外心与重心','共享面代价','源汇与最小割','提取三角面','水密性与失效边界','表壳重建','算法对比']
""")
s=s.replace('go(8)','go(16)').replace('go(9)','go(17)').replace('i>9)return','i>17)return').replace("+' / 10'","+' / 18'").replace("names.map((_,k)","titles.map((_,k)").replace('disabled=i===9','disabled=i===17').replace('i===0||i===8','i===0||i===16').replace('if(i===8)style','if(i===16)style').replace('page===9||page>0&&page<8','page!==0&&page!==16')
splice('.navGroup>button:after','@media(max-width:900px)','')
splice("tabs('cornerTabs'","tabs('netTabs'",'')
s=s.replace('二维拐角　·　优化后的代表点示意','二维拐角　·　分区与顶点').replace('由最近','由最近')
s=s.replace('常数项置零只平移误差值，最优位置不变。','上式为论文参数化。源码建网前补回 c = v*ᵀAv*，使局部最小值为零，最优位置不变。')
s=s.replace('4 个顶点各测 2 次。全负可作为内部种子，全正可作为外部种子。结合凸包等规则补充种子，图割处理剩下的四面体。','图割结束后，每个单元都有一个内外标签。孔洞和空腔也属于外部。只要沿相邻单元逐面对比，就能取出边界。')
s=s.replace('右侧按论文式（8）至（13）逐项展开。','右侧公式按论文式（8）至（13）展开，下方说明本地训练时如何计算残差。')
s=s.replace('第一项惩罚远离曲面的预测点，第二项惩罚没有被预测点覆盖的区域。','源码分别计算预测点到最近样本、样本到最近预测点的坐标差。每个方向先对平方距离取平均，再把两项相加。').replace('平方误差的最优解为样本法向的均值。两侧法向不同的区域，均值长度可能小于 1。','对每个样本找到最近代表点，将其预测法向减去样本法向，对三个分量的残差平方求均值。方向分散时最优均值长度可能小于 1。').replace('与直接优化时的求和不同，此损失对每个样本分别比较，理想的无约束解是外积的均值。法向反转不改变外积。','将预测 A 与样本单位法向的外积相减，对 9 个矩阵元素的残差平方求均值。法向翻转不改变外积。').replace('这一项只惩罚沿法向的偏移，切向移动可能没有代价。','每个样本用最近代表点对应的 v*。将位置差投影到样本法向，得到一个标量残差，再取平方均值。沿切平面移动不增加这一项。').replace('在平面区域，多个点具有相同切平面误差。这个弱约束帮助选择其中一个位置。','逐坐标计算 v* 与 p 的差并取平方均值。对 p 停止梯度，使这一项只向最优顶点分支及其共享主干传递。').replace('这里的占用指体素与表面相交。完全处于实体内部、没有表面样本的体素也属于负例。','本地脚本在掩码内计算 mean(max(0, (o − y)² − 0.01))。真实标签 y 为 0 或 1，绝对误差不超过 0.1 时不罚。若 y = 1、o = 0.7，单项为 0.08。')
s=s.replace('蓝色为内部，灰色为外部。橙色表示割边对应的公共面。拖动滑块，观察最小割如何改变两个待定节点的标签。容量为演示值。','蓝色为内、灰色为外。橙色是最小割对应的公共面，容量为示例值。').replace('示例三角相同','示例中三个角相同').replace('体素的八个格点','体素的八个角点')
s=s.replace('</header>','''</header><style>
#pages i{width:1.05em}.theory .panel #cut svg{max-height:25vh}.extra .panel svg{max-height:33vh}.extra .panel p{margin-top:.55em}.extra .panel .eq{margin:.85em auto}
#nav .subnav{max-height:78vh;overflow-y:auto}#nav .navGroup>button{padding:.55em .9em}
@media(min-width:901px) and (min-height:621px){section.extra.show{font-size:min(1.21vw,2.09vh)}.extra .panel{padding:1.15em 1.45em}.extra h2{font-size:1.87em}.extra .panel h3{margin-bottom:.4em}}
</style>''').replace('</script>',read('v.js')+'\n</script>')
Path('../index.html').write_text(s,encoding='utf8')
print(len(s),s.count('<section'),s.count('class="eq"'))
