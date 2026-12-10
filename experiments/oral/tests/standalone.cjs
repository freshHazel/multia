const {pathToFileURL} = require('node:url');
const {resolve} = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_PACKAGE || 'playwright');
(async () => {
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN,headless:true});
 try {
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const remote=[];
  await page.route(/^https?:/,async route=>{remote.push(route.request().url());await route.abort()});
  await page.goto(pathToFileURL(resolve(process.argv[2])).href);
  await page.getByRole('heading',{name:/Course ranking/}).waitFor();
  const count=await page.locator('aside button').count();
  if(count!==Number(process.argv[3]))throw Error('Unexpected cohort size '+count);
  await page.locator('aside button').last().click();
  await page.getByRole('slider').focus();await page.keyboard.press('Home');
  await page.locator('label').filter({has:page.getByRole('slider'),hasText:'selection_open'}).waitFor();
  if(remote.length||errors.length)throw Error(JSON.stringify({remote,errors}));
  console.log('Standalone replay passed offline for '+count+' students');
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
