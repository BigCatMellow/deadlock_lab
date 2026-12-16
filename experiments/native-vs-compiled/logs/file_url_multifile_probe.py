# Probe used for logs/file_url_multifile_probe.log. Builds made with a temporary vite.multi.config.js (svelte() only, no singlefile):
#   npx vite build -c vite.multi.config.js --base / --outDir /tmp/nvc_multi_abs ; same with --base ./ --outDir /tmp/nvc_multi_rel
from playwright.sync_api import sync_playwright
import json
res={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for k in ('abs','rel'):
        c=b.new_context(offline=True); pg=c.new_page(); errs=[]
        pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.goto(f'file:///tmp/nvc_multi_{k}/index.html'); pg.wait_for_timeout(500)
        res[k]={'status_text':pg.locator('#status').count() and pg.locator('#status').text_content(),'errors':errs}
        c.close()
    b.close()
print(json.dumps(res,indent=1))
