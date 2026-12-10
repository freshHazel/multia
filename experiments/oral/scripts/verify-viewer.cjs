const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {pathToFileURL}=require('node:url');
const {chromium}=require(process.env.PLAYWRIGHT_PACKAGE||'playwright');
(async()=>{
 const [html,folder,id,expected]=process.argv.slice(2);
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN,headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.route(/^https?:/,async route=>{errors.push('Unexpected network request');await route.abort()});
  await page.goto(pathToFileURL(path.resolve(html)).href);
  await page.getByRole('heading',{name:'Students',exact:true}).waitFor();
  if(await page.locator('aside button').count()!==Number(expected))throw Error('Invalid profile count');
  fs.mkdirSync(folder,{recursive:true});
  const metadata=await page.locator('#saved-run').evaluate(el=>{
   const d=JSON.parse(el.textContent);return {run_id:d.config.run_id,payload_sha256:d.payload_sha256,
     through_minute:d.events.at(-1).t,last_event:d.events.at(-1).id,status:d.status};
  });
  if(metadata.run_id!==id)throw Error('Run ID mismatch');
  const ids=['overview','profiles','evolution','inspector','encounters','channels','silence','flow','control'];
  for(const section of ids){
   await page.locator('nav a[href="#'+section+'"]').click();
   await page.locator('#'+section).scrollIntoViewIfNeeded();
   if(section==='control' && await page.locator('#saved-pair').count()){
    await page.getByRole('heading',{name:/matched submissions/}).waitFor();
    if(await page.locator('.choice-comparison > div').count()!==2)throw Error('Missing paired choices');
   }
   if(section==='inspector'){
    const reads=page.getByLabel(/Read source for/);
    if(await reads.count())await reads.selectOption({index:0});
   }
   await page.screenshot({path:path.join(folder,section+'.png')});
  }
  const slider=page.getByRole('slider');
  await slider.focus();await page.keyboard.press('Home');
  await page.locator('label').filter({has:slider,hasText:'selection_open'}).waitFor();
  if(errors.length)throw Error(errors.join('\n'));
  fs.writeFileSync(path.join(folder,'inspection.json'),JSON.stringify({...metadata,profiles:Number(expected),sections:ids,offline:true,html_sha256:crypto.createHash('sha256').update(fs.readFileSync(html)).digest('hex')},null,2));
  console.log(id,'offline inspection passed');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
