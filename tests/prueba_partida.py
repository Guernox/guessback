# Requiere: pip install playwright pillow && playwright install chromium; ffmpeg en el PATH es opcional (sin él no se prueba el vídeo).
# Uso: python tests/prueba_partida.py  -> crea ZIP falsos, juega una partida completa y guarda capturas en tests/tmp/
import json, zipfile, io, subprocess, asyncio
from PIL import Image
from playwright.async_api import async_playwright
import os,pathlib,shutil
D=str(pathlib.Path(__file__).parent/'tmp')+'/'; os.makedirs(D,exist_ok=True)
FF=shutil.which('ffmpeg')
if not FF: print('AVISO: no hay ffmpeg en el PATH; la prueba sigue sin el vídeo de ejemplo')
def mk(path, col, root='', js=True, n=30):
    if FF: subprocess.run([FF,'-y','-loglevel','error','-f','lavfi','-i','testsrc=size=180x320:duration=1','-c:v','libvpx',D+'v.webm'],check=True)
    items=[]
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for i in range(n):
            b=io.BytesIO(); Image.new('RGB',(180,320),(col[0],col[1],i*7)).save(b,'JPEG')
            y=2017+i%8; u=f'media/stories/{y}03/{col[0]}{i}.jpg'
            z.writestr(root+u,b.getvalue(), zipfile.ZIP_STORED if i%2 else zipfile.ZIP_DEFLATED)
            items.append({'uri':u,'creation_timestamp':1489000000+31557600*(i%8),'title':'x'})
        if FF: z.write(D+'v.webm',root+f'media/stories/202105/{col[0]}v.webm')
        z.writestr(root+'media/stories/202105/%dbad.jpg'%col[0],b'nope')
        z.writestr(root+'media/posts/202105/post.jpg',b'nope')
        if js: z.writestr(root+'your_instagram_activity/media/stories.json',json.dumps({'ig_stories':items}))
def mk_aud(path, n=20):
    # Formato "por audiencia": historias/mejores-amigos|todos-los-seguidores/AAAA/AAAA-MM-DD_HHMMSS_id.ext,
    # posters/ (no son historias) y metadata.json con ruta, timestamp y es_mejores_amigos (solo para la mitad).
    rows=[]
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for i in range(n):
            close=i%3==0; aud='mejores-amigos' if close else 'todos-los-seguidores'; y=2020+i%6
            b=io.BytesIO(); Image.new('RGB',(180,320),(30,i*10,220 if close else 120)).save(b,'JPEG')
            r=f'historias/{aud}/{y}/{y}-05-0{1+i%9}_120000_{1000+i}.jpg'; z.writestr(r,b.getvalue())
            z.writestr(f'posters/{aud}/{y}-05-01_120000_{1000+i}_poster.jpg',b.getvalue())
            if i%2: rows.append({'ruta':r,'es_mejores_amigos':close,'timestamp':1600000000+31557600*(i%6),'post_type':'story','media_type':'image'})
        z.writestr('metadata.json',json.dumps(rows)); z.writestr('README.txt','x'); z.writestr('indice.html','<p>x</p>')
mk_aud(D+'d.zip')
mk(D+'a.zip',(200,40)); mk(D+'b.zip',(40,200),root='instagram-b/',js=False); mk(D+'c.zip',(90,90),n=5)
zipfile.ZipFile(D+'empty.zip','w').writestr('x.txt','x') ; open(D+'no.zip','wb').write(b'hola'*50)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox'])
        g=await b.new_page(viewport={'width':390,'height':844}); errs=[]
        g.on('pageerror',lambda e:errs.append(str(e)))
        await g.goto(pathlib.Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()); await g.wait_for_timeout(800)
        shot=lambda n:g.screenshot(path=D+n+'.png')
        wide=lambda:g.evaluate('document.documentElement.scrollWidth')
        await shot('1home'); print('w',await wide())
        await g.click('#new')
        await g.fill('#name','X')
        for f in('no.zip','empty.zip'):
            await g.set_input_files('#zip',D+f); await g.wait_for_timeout(300); print(f,await g.inner_text('#addErr'))
        for n,f in(('Ana','a.zip'),('<b>Leo','b.zip'),('Sara','c.zip'),('Cayo','d.zip')):
            await g.fill('#name',n); await g.set_input_files('#zip',D+f); await g.wait_for_selector('#review:not([hidden])'); await g.wait_for_timeout(1500)
            print(n, await g.inner_text('#revOk'), await g.locator('.cell').count())
            if n=='Cayo':
                ma=await g.locator('.star[aria-pressed=true]').count(); print('Cayo mejores amigos',ma)
                assert ma==7, 'el formato por audiencia debe marcar 7 de 20 como mejores amigos'
            if n=='Ana':
                await g.click('#other'); await g.wait_for_timeout(800); print('otras',await g.inner_text('#revOk'))
                await g.click('#other'); await g.wait_for_timeout(1000)
                await g.locator('.cell>button:first-child').nth(1).click(); await g.locator('.star').nth(0).click(); await shot('2review'); print('w',await wide())
            await g.click('#revOk')
        await shot('3lobby'); print('w',await wide()); await g.click('[data-k=close]')
        await g.click('[data-v="20"]'); await g.locator('#secs [data-v="5"]').click(); await g.click('#start')
        await g.wait_for_timeout(5600); print('auto', await g.inner_text('.now'))
        for i in range(20):
            if i: await g.wait_for_selector('#ready'); await g.click('#ready')
            await g.click('#ready'); await g.locator('[data-h]').first.click()
            if i==0: await shot('5reveal'); print('w',await wide())
            await g.click('#next')
        await g.wait_for_timeout(200); print(await g.inner_text('#end')); await shot('6end')
        await g.click('#wipe'); await g.click('#demo'); await g.click('#start'); await g.wait_for_selector('#ready'); await g.wait_for_timeout(300); await shot('4play')
        await g.set_viewport_size({'width':360,'height':640}); await g.wait_for_timeout(100); await shot('7small'); print('w',await wide())
        await g.click('#ready');await g.click('#ready'); await shot('8small'); print('errs',errs)
        await b.close()
    ims=[Image.open(D+f+'.png').convert('RGB').resize((390,844)) if f[0]!='7' and f[0]!='8' else Image.open(D+f+'.png').convert('RGB') for f in('1home','2review','3lobby','4play','5reveal','6end','7small','8small')]
    s=Image.new('RGB',(1600,1700),'white')
    for i,m in enumerate(ims): s.paste(m,(i%4*400,i//4*850))
    s.save(D+'sheet.png')
asyncio.run(main())
