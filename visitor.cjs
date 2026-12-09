const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try {
  const page=await browser.newPage({viewport:{width:320,height:740}});
  await page.goto('http://localhost:5173');
  const region=page.getByRole('region',{name:'Numeric distribution'});
  const select=region.getByRole('combobox',{name:'Column'});
  async function upload(file) {
   await page.goto('http://localhost:5173');
   await page.locator('input[type=file]').setInputFiles(file);
   await page.waitForURL('**/profile');
   await select.waitFor();
  }
  await upload('sample_data/sales.csv');
  assert.equal(await select.inputValue(),'sales');
  const labelValues=await region.locator('dd').allTextContents();
  assert.deepEqual(labelValues.slice(1,-1),['488','950','1312.75']);
  assert.match(await region.innerText(),/15 observed · 0 missing/);
  await select.focus();await page.keyboard.press('ArrowDown');assert.equal(await select.inputValue(),'quantity');
  const box=await region.boundingBox();assert.ok(box.x>=0 && box.x+box.width<=321);
  await upload({name:'ages.csv',mimeType:'text/csv',buffer:Buffer.from('student,age,empty\na,,\nb,28,\nc,,\n')});
  assert.match(await region.innerText(),/1 observed · 2 missing/);assert.deepEqual(await region.locator('dd').allTextContents(),Array(5).fill('28'));
  await select.focus();await page.keyboard.press('ArrowDown');assert.equal(await select.inputValue(),'empty');
  assert.match(await region.innerText(),/0 observed · 3 missing/);assert.equal(await region.locator('dd').count(),0);
  console.log(JSON.stringify({width:320,sales:labelValues,keyboard:'sales to quantity; age to empty',constant:28,emptyObserved:0}));
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
