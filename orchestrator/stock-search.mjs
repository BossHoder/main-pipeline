/** Read-only catalogue search. Never click an item, acquire a licence or save media. */
const sites = {
  envato: 'https://elements.envato.com/stock-video',
  storyblocks: 'https://www.storyblocks.com/video',
  artgrid: 'https://artgrid.io/'
};
const domains = {envato:['envato.com'],storyblocks:['storyblocks.com'],artgrid:['artgrid.io']};
function allowed(u,provider) {
  return u.protocol==='https:' && !u.port && !u.username && !u.password &&
    domains[provider].some(d=>u.hostname===d || u.hostname.endsWith('.'+d)) &&
    !/\/(?:download|license|purchase|checkout|billing|login|signin|register|account)(?:[\/.]|$)/i.test(decodeURIComponent(u.pathname));
}
export function item(provider,href) {
  try {
    const u=new URL(href);
    if (!allowed(u,provider) || /token|signature|credential|api_key/i.test(u.search)) return null;
    const path=decodeURIComponent(u.pathname).replace(/\/+$/,'');
    if (/\/(?:search|browse|collections?|categories|catalog)(?:\/|$)/i.test(path)) return null;
    const matched={
      envato:/\/[^/]+-([A-Z0-9]{6,12})$/,
      storyblocks:/\/video\/(?:stock|clip)\/([^/]+)$/i,
      artgrid:/\/(?:clip|footage-clip)\/(?:[^/]+\/)*(\d+)(?:\/[^/]+)?$/i
    }[provider].exec(path);
    if (!matched) return null;
    u.search='';u.hash='';
    return {provider,item_id:matched[1],url:u.href};
  } catch { return null; }
}
async function guard(page) {
  const title=await page.title();
  const text=await page.locator('body').innerText({timeout:5000});
  if (/captcha|verify you are human|access denied|just a moment|are you a robot|too many requests/i.test(title+' '+text.slice(0,600)))
    throw Error('access_check');
}
async function links(page) {
  return page.locator('a[href]').evaluateAll(nodes=>nodes.map(a=>({
    href:a.href,title:(a.getAttribute('aria-label') || a.title || a.innerText || a.querySelector('img')?.alt || '').trim().slice(0,220)
  })));
}
async function search(ctx,provider,query) {
  const page=await ctx.newPage();
  let blocked=false;
  try {
    page.setDefaultTimeout(9000);
    page.on('response',r=>{
      if(r.request().isNavigationRequest() && [202,401,403,429].includes(r.status())) blocked=true;
    });
    const response=await page.goto(sites[provider],{waitUntil:'domcontentloaded',timeout:30000});
    if (!response || response.status()!==200 || blocked) throw Error('catalog_unavailable');
    await guard(page);
    const input=page.locator('input:is([type=search],[role=searchbox],[placeholder*="search" i],[aria-label*="search" i],[name=q],[name=search]):visible').first();
    await input.waitFor();
    const old=new Set((await links(page)).map(l=>item(provider,l.href)?.item_id).filter(Boolean));
    await input.fill(query);
    await input.press('Enter');
    const found=new Map();
    for(let i=0;i<6;i++){
      await page.waitForTimeout(1200);
      if(blocked || !allowed(new URL(page.url()),provider)) throw Error('access_check');
      await guard(page);
      for (const link of await links(page)) {
        const rec=item(provider,link.href);
        if(rec && !old.has(rec.item_id) && (!found.has(rec.item_id) || link.title))
          found.set(rec.item_id,{...rec,title:link.title});
      }
      if(found.size && i>=2) break;
    }
    return [...found.values()];
  } finally {await page.close();}
}
export async function discover(browser,jobs) {
  const output=[],paused=new Set();
  for (const [provider,entry] of Object.entries(sites)){
    if(!jobs.some(j=>j.providers.includes(provider))) continue;
    const ctx=await browser.newContext({acceptDownloads:false,serviceWorkers:'block',permissions:[]});
    await ctx.route('**/*',route=>{
      const req=route.request();
      try {
        const u=new URL(req.url());
        if(!['GET','HEAD','OPTIONS'].includes(req.method()) ||
           ['media','image','font'].includes(req.resourceType()) ||
           /\.(mp4|mov|mxf|webm|m3u8|ts|zip)$/i.test(u.pathname) ||
           /\/(?:download|purchase|checkout|license|subscribe)(?:\/|$)/i.test(decodeURIComponent(u.pathname)) ||
           (req.isNavigationRequest() && !allowed(u,provider))) return route.abort();
        return route.continue();
      } catch { return route.abort(); }
    });
    try {
      for(const job of jobs){
        if(!job.providers.includes(provider) || paused.has(provider)) continue;
        const record={provider,query:job.query,lang:job.lang,need:job.need};
        try {
          const hits=await search(ctx,provider,job.query);
          output.push({...record,status:hits.length?'candidates':'review',hits});
        } catch(e) {
          paused.add(provider);
          output.push({...record,status:'paused',reason:['access_check','catalog_unavailable'].includes(e.message)?e.message:'search_unavailable',hits:[]});
        }
      }
    } finally {await ctx.close();}
  }
  return output;
}
