"""Interactive one-time import. No plaintext logging, remote access only on a user click."""
import sys,os,logging,asyncio,threading,queue,time
from pathlib import Path
import reader
from net_policy import safe, restrict
import tkinter as tk
from tkinter import ttk
logging.disable(logging.CRITICAL)
os.environ.pop('SSLKEYLOGFILE',None)
cloud_mode='--cloud' in sys.argv
def consume():
    try:
        watcher,token=reader.watch(frames)
        try:
            while not done.is_set():
                try:
                    frame,addr=frames.get(timeout=1)
                    if len(frame)>11 and frame[1]&1 and frame[0]&0x48==0x48:
                        mac=frame[5:11] if frame[0]&16 else addr
                        if mac not in samples and not samples:messages.put("收到温湿度计广播，可继续。")
                        samples[mac]=(frame,mac)
                        if not busy.is_set() and len(samples)>1:messages.put('发现多个设备，请只保留一台在附近。')
                        done.wait(2)
                except queue.Empty:pass
        finally:watcher.stop();watcher.remove_received(token)
    except Exception:messages.put('蓝牙不可用，请检查适配器后重开。')

async def fetch(user,password,mac):
    sys.path.insert(0,str(reader.BASE/'login'/'xiaomi_ble'))
    sys.path.insert(0,str(reader.BASE/'login'))
    from aiohttp import ClientSession,ClientTimeout
    import cloud
    async with ClientSession(middlewares=(restrict,),timeout=ClientTimeout(total=24)) as sess:
        client=cloud.XiaomiCloudTokenFetch(user,password,sess)
        try:
            device=await client.get_device_info(mac[::-1].hex(),['cn'])
        except cloud.XiaomiCloudTwoFactorAuthenticationException as e:
            from urllib.parse import urlparse
            p=urlparse(e.url)
            if p.scheme=='https' and p.hostname=='account.xiaomi.com':
                import webbrowser
                webbrowser.open(safe(e.url,'account.xiaomi.com'))
                raise LookupError('请在小米官方页面验证，再重新登录。')
            raise LookupError('需要小米账号二次验证。')
        except cloud.XiaomiCloudInvalidAuthenticationException:
            raise LookupError('小米未通过登录，请核对账号或改用本地导入。')
        if not device:raise LookupError('中国大陆区未找到该设备的密钥。')
        return device.bindkey

def submit(user,secret,sample):
    try:
        frame,mac=sample
        key=asyncio.run(fetch(user,secret,mac)) if cloud_mode else secret
        key=key.strip()
        if len(bytes.fromhex(key))!=16 or reader.parse(frame,mac,bytes.fromhex(key))[0] not in ('ok','seen'):
            raise LookupError('该密钥未通过广播校验，未保存。')
        reader.store_key(key)
        messages.put('密钥已验证并加密保存。窗口即将关闭。')
        done.set()
    except LookupError as e:
        messages.put(str(e) if type(e) is LookupError else '未获取到密钥。')
    except ImportError:messages.put('登录组件缺失，请检查本地依赖。')
    except TimeoutError:messages.put('小米服务连接超时，未保存。')
    except OSError:messages.put('网络连接或本地保存失败。')
    except ValueError:messages.put('服务响应或密钥格式异常，未保存。')
    except Exception:messages.put('导入失败，未记录登录信息。')
    finally:busy.clear()

def click():
    if busy.is_set() or done.is_set():return
    if len(samples)!=1:
        status.set('请等到收到一台已绑定温湿度计的加密广播。');return
    if not password.get() or (cloud_mode and not account.get()):return
    busy.set()
    info=(account.get(),password.get(),next(iter(samples.values())))
    password.delete(0,'end')
    status.set('正在校验，请稍候…')
    threading.Thread(target=submit,args=info,daemon=True).start()

def update():
    while not messages.empty():status.set(messages.get())
    if done.is_set():app.after(2800,app.destroy)
    else:app.after(300,update)

if __name__=='__main__':
    done,busy=threading.Event(),threading.Event()
    frames=queue.Queue(4);messages=queue.Queue();samples={}
    app=tk.Tk();app.title('MiClimate · 温湿度计 3 mini')
    app.resizable(False,False);app.attributes("-topmost",True);app.after(2000,lambda:app.attributes("-topmost",False))
    box=ttk.Frame(app,padding=22);box.pack()
    ttk.Label(box,text='一次性登录小米 · 中国大陆' if cloud_mode else '本地导入 Bind Key',font=('Microsoft YaHei UI',13)).pack(anchor='w')
    ttk.Label(box,text='通过第三方 xiaomi-ble 库访问小米服务，查询本机收到的设备。\n仅保存此温湿度计的密钥，不保存账号密码。' if cloud_mode else '输入此设备的 32 位十六进制密钥。仅在本机校验和保存。').pack(anchor='w',pady=10)
    account=ttk.Entry(box,width=48)
    if cloud_mode:
        ttk.Label(box,text='小米账号').pack(anchor='w');account.pack(fill='x',pady=4)
    ttk.Label(box,text='小米密码' if cloud_mode else 'Bind Key').pack(anchor='w')
    password=ttk.Entry(box,show='*',width=48);password.pack(fill='x',pady=4)
    status=tk.StringVar(value='等待加密广播，可能需要几分钟。')
    ttk.Label(box,textvariable=status,wraplength=365).pack(anchor='w',pady=12)
    ttk.Button(box,text='登录并导入' if cloud_mode else '校验并保存',command=click).pack(anchor='e')
    app.bind('<Return>',lambda e:click())
    app.report_callback_exception=lambda *args:status.set('操作失败，请关闭后重试。')
    threading.Thread(target=consume,daemon=True).start()
    update();app.mainloop();done.set()
