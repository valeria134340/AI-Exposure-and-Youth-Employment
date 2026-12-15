const {chromium}=require('playwright'),path=require('path'),url=require('url'),assert=require('assert');
(async()=>{
const d=path.resolve(__dirname,'..'),browser=await chromium.launch({channel:process.env.BROWSER||'msedge',headless:true})
try{
const page=await browser.newPage({viewport:{width:1360,height:920}})
const errors=[]
page.on('pageerror',e=>errors.push(e.message))
await page.goto(url.pathToFileURL(path.join(d,'index.html')).href)
assert.equal(await page.locator('#status').innerText(),'1–8 of 55')
await page.emulateMedia({media:'print'})
const space=await page.locator('article').evaluateAll(aa=>aa.map(a=>Math.round(a.querySelector('footer').getBoundingClientRect().top-Array.from(a.children).filter(x=>x.tagName!='FOOTER'&&x.offsetHeight).at(-1).getBoundingClientRect().bottom)))
console.log('Space above footers (px)',space)
await page.pdf({path:path.join(d,'report.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true})
await page.emulateMedia({media:'screen'})
for(const width of [1360,390]){
await page.setViewportSize({width,height:850})
assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
await page.click('#next')
assert.equal(await page.innerText('#status'),'9–16 of 55')
await page.click('#prev')
await page.fill('#q','market research')
assert((await page.innerText('#rows')).includes('82,000'))
await page.selectOption('#scope','all')
await page.fill('#q','15-2051')
assert((await page.innerText('#rows')).includes('34.6%'))
await page.fill('#q','Musicians and singers')
assert(!(await page.innerText('#rows')).includes('$'))
await page.fill('#q','')
await page.selectOption('#sort','5')
assert((await page.innerText('#rows')).includes('$'))
await page.selectOption('#sort','3')
assert.equal(await page.innerText('#status'),'1–8 of 831')
await page.reload()
}
assert.deepEqual(errors,[])
assert(space.every(x=>x>0))
console.log('Offline browser checks passed.')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
