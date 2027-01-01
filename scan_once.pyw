import sys,logging,os,time,asyncio,queue,threading,tkinter as tk
from net_policy import safe, restrict
import reader
sys.path[:0]=[str(reader.BASE/'login'),str(reader.BASE/'login/xiaomi_ble')]
logging.disable(logging.CRITICAL)
os.environ.pop('SSLKEYLOGFILE',None)
import cloud,aiohttp
ui=queue.Queue()
def show(s,img=None):ui.put((s,img))
async def lookup(c,mac):
    homes=(await c.get_homes('cn'))['result']['homelist']
    for h in homes:
        reply=await c.get_devices('cn',h['id'],c.userId)
        for d in ((reply or {}).get('result') or {}).get('device_info',[]):
            if str(d.get('mac','')).replace(':','').lower()!=mac[::-1].hex():continue
            if not d.get('did','').startswith('blt.'):continue
            result=await c.get_beaconkey('cn',d['did'])
            return result['result']['beaconkey']
async def work(q):
    global phase
    phase='获取二维码'
    async with aiohttp.ClientSession(middlewares=(restrict,),timeout=aiohttp.ClientTimeout(total=20)) as session:
        c=cloud.XiaomiCloudConnector('','',session)
        params=dict(_qrsize='320',qs='%3Fsid%3Dxiaomiio%26_json%3Dtrue',callback='https://sts.api.io.mi.com/sts',_hasLogo='false',sid='xiaomiio',serviceParam='',_locale='zh_CN',_dc=str(int(time.time()*1000)))
        async with session.get('https://account.xiaomi.com/longPolling/loginUrl',params=params,allow_redirects=False) as r:
            if r.status!=200:raise ValueError()
            meta=c.to_json(await r.text())
        async with session.get(safe(meta['qr'],'account.xiaomi.com'),allow_redirects=False) as r:
            if r.status!=200:raise ValueError()
            data=bytearray()
            async for part in r.content.iter_chunked(16384):
                data.extend(part)
                if len(data)>1048576:raise ValueError()
            img=bytes(data)
            if len(img)<24 or any(not 0<int.from_bytes(img[i:i+4],'big')<=1024 for i in (16,20)):raise ValueError()
            if not img.startswith(b'\x89PNG'):raise ValueError()
        show('请用米家 App 扫码，确认登录小米账号',img)
        phase='扫码确认'
        until=time.monotonic()+min(300,int(meta['timeout']))
        while time.monotonic()<until:
            try:
                async with session.get(safe(meta['lp'],'account.xiaomi.com'),timeout=aiohttp.ClientTimeout(total=25),allow_redirects=False) as r:
                    if r.status==200:
                        result=c.to_json(await r.text())
                        break
                    if r.status not in (204,408,504):raise ValueError()
                await asyncio.sleep(1)
            except asyncio.TimeoutError:continue
        else:raise TimeoutError()
        phase='小米授权'
        show('正在确认授权…')
        c.userId=result['userId']
        c._ssecurity=result['ssecurity']
        c._location=safe(result['location'],'api.io.mi.com')
        c._cookies={}
        if not await c._login_step_3():raise ValueError()
        phase='等待加密广播'
        show('已授权，等待温湿度计广播。请退出手机设备详情页。')
        def sample():
            end=time.monotonic()+420
            while time.monotonic()<end:
                try:f,a=q.get(timeout=2)
                except queue.Empty:continue
                if len(f)>15 and f[1]&1 and f[0]&72==72:return f,f[5:11] if f[0]&16 else a
            raise TimeoutError()
        frame,addr=await asyncio.to_thread(sample)
        phase='匹配温湿度计'
        show('已收到广播，正在匹配这台设备…')
        key=await lookup(c,addr)
        if not key:show('未匹配到这台设备。请确认扫码账号和大陆地区。');return
        phase='校验密钥'
        if reader.parse(frame,addr,bytes.fromhex(key))[0] not in ('ok','seen'):raise ValueError()
        reader.store_key(key)
        show('验证成功。已保存到本机，等待面板更新。')
def go():
    global phase
    phase='蓝牙'
    try:
        q=queue.Queue(100)
        w,t=reader.watch(q)
        try:asyncio.run(work(q))
        finally:w.stop();w.remove_received(t)
    except Exception as e:show(phase+'未完成 · '+type(e).__name__)
def update():
    while not ui.empty():
        text,data=ui.get()
        pic.image=tk.PhotoImage(data=data) if data else None
        pic.configure(image=pic.image or '')
        status.configure(text=text)
        if text.startswith('验证成功'):root.after(4500,root.destroy)
    root.after(300,update)
if __name__=='__main__':
    root=tk.Tk();root.title('MiClimate · 小米扫码授权')
    root.attributes('-topmost',True)
    tk.Label(root,text='米家温湿度计 3 mini',font=('Microsoft YaHei UI',15)).pack(pady=12)
    pic=tk.Label(root);pic.pack()
    status=tk.Label(root,text='正在获取二维码…',wraplength=370,font=('Microsoft YaHei UI',11))
    status.pack(padx=22,pady=10)
    tk.Label(root,text='仅导入本台设备的密钥 · 不保存登录会话',fg='#526870').pack(pady=10)
    root.minsize(410,180)
    threading.Thread(target=go,daemon=True).start()
    update();root.mainloop()
