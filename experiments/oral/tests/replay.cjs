const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_PACKAGE || 'playwright');
(async () => {
 const browser = await chromium.launch({executablePath:process.env.CHROME_BIN, headless:true});
 try {
  const page = await browser.newPage();
  const root = path.resolve('frontend/dist');
  await page.route('http://replay.test/**', route => {
   const name = new URL(route.request().url()).pathname.slice(1) || 'index.html';
   return route.fulfill({path:path.join(root,name)});
  });
  await page.goto('http://replay.test/');
  await page.locator('input[type=file]').setInputFiles(process.argv[2]);
  await page.getByRole('heading',{name:'Students',exact:true}).waitFor();
  const expected = JSON.parse(fs.readFileSync(process.argv[2])).config.count;
  if(await page.locator('aside button').count() !== expected) throw Error('Student count mismatch');
  await page.locator('aside button').last().click();
  if(await page.locator('article details').count() !== 6) throw Error('Missing ranking or profile');
  if(process.argv[3]) {
   await page.getByText('Paired network results',{exact:true}).click();
   await page.getByLabel('Open comparison').setInputFiles(process.argv[3]);
   await page.getByRole('columnheader',{name:'Isolation',exact:true}).waitFor();
  }
  await page.getByRole('slider').focus(); await page.keyboard.press('Home');
  await page.locator('label').filter({has:page.getByRole('slider'),hasText:'selection_open'}).waitFor();
  console.log('Saved-run import, profile navigation and timeline rewind passed');
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
