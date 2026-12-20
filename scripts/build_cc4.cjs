const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
for (const dir of ['charts/cc4','data/cc4','images/cc4']) fs.mkdirSync(path.join(root,dir),{recursive:true});
const rows = [
 {month:'October 2022',date:'2022-10-01',inflation:11.1,label:'11.1%'},
 {month:'November 2022',date:'2022-11-01',inflation:10.7,label:'10.7%'},
 {month:'December 2022',date:'2022-12-01',inflation:10.5,label:'10.5%'},
 {month:'January 2023',date:'2023-01-01',inflation:10.1,label:'10.1%'}
];
const schema='https://vega.github.io/schema/vega-lite/v6.json';
const x={field:'month',type:'ordinal',sort:rows.map(r=>r.month),axis:{title:null,labelAngle:0,labelExpr:"split(datum.label, ' ')",labelPadding:10},scale:{paddingInner:0.36,paddingOuter:0.18}};
const y={field:'inflation',type:'quantitative',scale:{domain:[8,12],zero:false,nice:false},axis:{title:null,values:[8,10,12],labelExpr:"datum.value + '%'",grid:false}};
const replicate={
 '$schema':schema,description:'Replication of HM Treasury February 2023 inflation graphic. Truncated bar baseline of 8%, retained deliberately for comparison.',
 width:444,height:360,background:'#c81920',padding:{left:110,right:80,top:70,bottom:45},
 title:{text:['AN UPDATE ON JANUARY','INFLATION STATISTICS'],font:'Arial',fontSize:30,fontWeight:'bold',color:'white',anchor:'middle',offset:48,lineHeight:38},
 data:{url:'data/cc4/uk_cpi.csv'},
 layer:[
 {mark:{type:'bar',color:'#ffffff'},encoding:{x,y,y2:{datum:8}}},
 {mark:{type:'text',color:'#a83c40',fontSize:18},encoding:{x,y:{datum:9.36},text:{field:'label'}}}
 ],
 config:{view:{stroke:null},axis:{labelColor:'white',labelFont:'Arial',labelFontSize:14,domainColor:'white',domainWidth:1.2,tickColor:'white'},axisY:{ticks:false,labelPadding:8},axisX:{tickSize:8}}
};
const improve={
 '$schema':schema,description:'UK CPI annual inflation for the same four months, with bars anchored at zero and direct value labels.',
 width:600,height:340,background:'white',padding:20,
 title:{text:'UK consumer price inflation',subtitle:'Annual change in CPI (%) | October 2022 to January 2023',anchor:'start',fontSize:24,subtitleFontSize:13,offset:26,color:'#182d3b',subtitleColor:'#596673'},
 data:{url:'data/cc4/uk_cpi.csv'},
 layer:[
 {mark:{type:'bar',color:'#087f8c',width:{band:0.58}},encoding:{x,y:{field:'inflation',type:'quantitative',scale:{domain:[0,12],zero:true,nice:false},axis:{title:null,values:[0,2,4,6,8,10,12],labelExpr:"datum.value + '%'",domain:false,tickSize:0,labelPadding:8,gridColor:'#e7ecef'}},y2:{datum:0},tooltip:[{field:'date',type:'temporal',title:'Month',format:'%B %Y'},{field:'inflation',type:'quantitative',title:'Annual CPI inflation (%)',format:'.1f'}]}},
 {mark:{type:'text',dy:-12,fontSize:16,fontWeight:'bold',color:'#182d3b'},encoding:{x,y:{field:'inflation',type:'quantitative'},text:{field:'label'}}}
 ],
 config:{view:{stroke:null},font:'Arial',axis:{labelColor:'#34424f',domainColor:'#bac6cd'},axisX:{ticks:false}}
};
for (const [name,spec] of [['treasury_replication',replicate],['uk_cpi_improved',improve]]) fs.writeFileSync(path.join(root,'charts/cc4',name+'.json'),JSON.stringify(spec,null,2)+'\n');
fs.writeFileSync(path.join(root,'data/cc4/uk_cpi.csv'),'month,date,inflation,label\n'+rows.map(r=>[JSON.stringify(r.month),r.date,r.inflation,r.label].join(',')).join('\n')+'\n');
