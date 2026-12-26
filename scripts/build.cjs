const fs=require('node:fs'),path=require('node:path'),esbuild=require('esbuild');
const root=path.resolve(__dirname,'..');process.chdir(root);
const read=p=>fs.readFileSync(p,'utf8').replace(/^\uFEFF/,'');
const replace=(text,token,value)=>{if(text.split(token).length!==2)throw Error('模板标记异常: '+token);return text.replace(token,()=>value)};
esbuild.buildSync({entryPoints:['src/town.js'],bundle:true,minify:true,outfile:'assets/app.js',legalComments:'eof',target:['chrome100','safari15']});
fs.copyFileSync('src/postcard.js','assets/postcard.js');fs.copyFileSync(require.resolve('html2canvas/dist/html2canvas.min.js'),'assets/html2canvas.min.js');
for(const lite of [false,true]){
 const albumTags=JSON.parse(read('assets/albums-'+(lite?'lite':'full')+'.json')).map((a,i)=>'<script id="album-'+i+'" type="application/json">'+JSON.stringify(a).replace(/</g,'\\u003c')+'</script>').join('\n');
 let page=read('src/viewer.html');
 for(const [key,val] of Object.entries({ROUTEDATA:read('assets/route.json'),BINHERE:lite?'':'external',ALBUMTAGS:albumTags,PREVIEWDATA:read('assets/previews.json'),POSTCARDTYPE:read('assets/postcard-type.json'),FALLBACKJS:read('src/fallback.js')}))page=replace(page,key,val);
 page=replace(page,'data:audio/mpeg;base64,MUSICFILE','assets/winter.mp3');page=replace(page,'data:audio/mpeg;base64,AMBIENCEFILE','assets/shore.mp3');
 page=replace(page,'<script>JSBUNDLE</script>',lite?'':'<script src="assets/app.js" defer></script>');
 page=replace(page,'<script>HTML2CANVAS</script>','<script src="assets/html2canvas.min.js"></script>');page=replace(page,'<script>POSTCARDJS</script>','<script src="assets/postcard.js"></script>');
 fs.writeFileSync(lite?'app-lite.html':'app.html',page);
 let wrapper=read('src/orientation.html');wrapper=replace(wrapper,'SCENE_SOURCE','');wrapper=replace(wrapper,'SCENE_LOAD',"f.src='"+(lite?'app-lite.html':'app.html')+"';");fs.writeFileSync(lite?'lite.html':'index.html',wrapper);
}
console.log('Christmas Memories V12 · 主站及轻享版构建完成');
