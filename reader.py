"""MiClimate 1.1.0. Passive MiBeacon v5 listener for MJWSD06MMC. No GATT."""
from pathlib import Path
import tempfile,os,sys,ctypes as ct,struct,time,math,json,queue
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE/'vendor'))
DATA=Path(os.environ['LOCALAPPDATA'])/'MiClimate'
FIELDS=('temperature','humidity','battery')
DAY=86400
class Blob(ct.Structure):
    _fields_=[('length',ct.c_uint32),('pointer',ct.c_void_p)]

def protect(b,unlock=False):
    raw=ct.create_string_buffer(b)
    src=Blob(len(b),ct.addressof(raw))
    dst=Blob()
    func=ct.windll.crypt32.CryptUnprotectData if unlock else ct.windll.crypt32.CryptProtectData
    if not func(ct.byref(src),None,None,None,None,1,ct.byref(dst)):
        raise ValueError('Windows protection error')
    try:return ct.string_at(dst.pointer,dst.length)
    finally:
        ct.memset(dst.pointer,0,dst.length)
        ct.windll.kernel32.LocalFree(ct.c_void_p(dst.pointer))

def atomic(p,b):
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
        tmp=Path(f.name)
        try:f.write(b)
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:os.replace(tmp,p)
    finally:tmp.unlink(missing_ok=True)

def store_key(text):
    key=bytes.fromhex(text.strip())
    if len(key)!=16:raise ValueError('expected 16 bytes')
    DATA.mkdir(parents=True,exist_ok=True)
    atomic(DATA/'bind.dpapi',protect(key))

def parse(frame,addr,key):
    if len(frame)<5 or frame[2:4]!=b'\xb5\x55' or frame[1]>>4!=5:return 'other',{}
    flags=frame[0]
    if flags&128:return 'other',{}
    if not frame[1]&1:return 'pair',{}
    if not flags&64:return 'other',{}
    i=5
    if flags&16:
        if len(frame)<11:return 'bad',{}
        addr=frame[5:11]
        i=11
    if flags&32:
        if len(frame)<=i:return 'bad',{}
        i+=2 if frame[i]&32 else 1
    if not flags&8:return 'plain',{}
    if not key:return 'key',{}
    if len(frame)<i+10:return 'bad',{}
    from cryptography.hazmat.primitives.ciphers.aead import AESCCM
    from cryptography.exceptions import InvalidTag
    try:
        payload=AESCCM(key,tag_length=4).decrypt(addr+frame[2:5]+frame[-7:-4],frame[i:-7]+frame[-4:],b'\x11')
    except (ValueError,InvalidTag):return 'invalid',{}
    out={}
    while payload:
        if len(payload)<3 or len(payload)<3+payload[2]:return 'bad',{}
        tag,n=struct.unpack_from('<HB',payload)
        val,payload=payload[3:3+n],payload[3+n:]
        if tag in (0x4801,0x4808,0x4c01,0x4c08) and n==4:
            v=struct.unpack('<f',val)[0]
            if math.isfinite(v) and (-50 if tag in (0x4801,0x4c01) else 0)<=v<=100:
                out[FIELDS[int(tag in (0x4808,0x4c08))]]=round(v,2)
        elif tag in (0x4802,0x4803,0x4c02,0x4c03,0x5003) and n==1 and val[0]<=100:
            out['battery' if tag in (0x4803,0x4c03,0x5003) else 'humidity']=val[0]
        elif tag==0x1004 and n==2:out['temperature']=struct.unpack('<h',val)[0]/10
        elif tag==0x1006 and n==2 and int.from_bytes(val,'little')<=1000:out['humidity']=int.from_bytes(val,'little')/10
        elif tag==0x100a and n==1 and val[0]<=100:out['battery']=val[0]
        elif tag==0x100d and n==4:
            t,h=struct.unpack('<hH',val)
            if -500<=t<=1000 and h<=1000:out.update(temperature=t/10,humidity=h/10)
    return ('ok' if out else 'seen'),out

def add(rows,now,values):
    rows[:]=[r for r in rows if now-DAY<r[0]<=now]
    if not values:return
    if not rows or rows[-1][0]//60!=now//60:rows.append([now,None,None,None])
    for j,k in enumerate(FIELDS,1):
        if k in values:rows[-1][j]=values[k]

def display(rows,now,status):
    latest=[next(((r[0],r[i]) for r in reversed(rows) if r[i] is not None),(0,'-')) for i in range(1,4)]
    top=' '.join(map(str,[now,status]+[v for pair in latest for v in pair]))
    # Fixed 10-minute time bins for both sparklines. No interpolation.
    buckets=[['-','-'] for _ in range(144)]
    for row in rows:
        j=143-(now-row[0])//600
        if 0<=j<144:
            for k,v in enumerate(row[1:3]):
                if v is not None:buckets[j][k]=str(v)
    return (top+'\n'+'\n'.join(' '.join(v) for v in buckets)+'\n').encode('ascii')

def watch(q):
    from winrt.windows.devices.bluetooth.advertisement import BluetoothLEAdvertisementWatcher,BluetoothLEScanningMode,BluetoothLEAdvertisementBytePattern
    from winrt.windows.storage.streams import DataWriter
    watcher=BluetoothLEAdvertisementWatcher()
    watcher.scanning_mode=BluetoothLEScanningMode.PASSIVE
    writer=DataWriter()
    writer.write_bytes(b'\x95\xfe')
    pattern=BluetoothLEAdvertisementBytePattern(0x16,0,writer.detach_buffer())
    watcher.advertisement_filter.byte_patterns.append(pattern)
    def receive(sender,event):
        try:
            for item in event.advertisement.get_sections_by_type(0x16):
                d=bytes(item.data)
                if d[:2]==b'\x95\xfe' and d[4:6]==b'\xb5\x55' and not q.full():
                    q.put_nowait((d[2:],int(event.bluetooth_address).to_bytes(6,'little')))
        except (OSError,ValueError,queue.Full):pass
    token=watcher.add_received(receive)
    watcher.start()
    return watcher,token

def run(skin):
    lock=ct.windll.kernel32.CreateMutexW
    lock.restype=ct.c_void_p
    handle=lock(None,False,'Local\\MiClimatePassiveListener')
    if not handle or ct.windll.kernel32.GetLastError()==183:return
    DATA.mkdir(parents=True,exist_ok=True)
    path=DATA/'last24.json'
    kpath=DATA/'bind.dpapi'
    try:rows=json.loads(path.read_text('ascii'))
    except FileNotFoundError:rows=[]
    q=queue.Queue(maxsize=48)
    w=None
    status='waiting'
    key=None
    revision=-1
    report=retry=0
    prev=None
    while True:
        now=int(time.time())
        try:
            if now-(skin/'pulse').stat().st_mtime>55:break
        except FileNotFoundError:break
        if w is None and now>=retry:
            try:
                w,token=watch(q)
                status='waiting'
            except (OSError,RuntimeError):
                status='radio';retry=now+45
        if w is not None and int(w.status) in (3,4):
            w.remove_received(token);w=None
            status='radio';retry=now+30
        changed=False
        if now>=report:
            stamp=kpath.stat().st_mtime_ns if kpath.exists() else 0
            if revision!=stamp:
                try:
                    key=protect(kpath.read_bytes(),True) if stamp else None
                    status='waiting' if w else 'radio'
                    revision=stamp
                    prev=None
                except (ValueError,OSError):status='invalid';key=None
        try:
            frame,addr=q.get(timeout=2)
            if frame==prev:continue
            prev=frame
            result,values=parse(frame,addr,key)
            if values:
                add(rows,now,values)
                changed=True;status='ok'
            elif result not in ('seen','other','bad') and status!='ok':status=result
            elif result=='seen' and status=='waiting':status='seen'
        except queue.Empty:pass
        if now>=report or changed:
            n=len(rows);add(rows,now,{})
            if changed or n!=len(rows):atomic(path,json.dumps(rows,separators=(',',':')).encode())
            atomic(skin/'climate.dat',display(rows,now,status))
            report=now+15
    if w is not None:w.stop();w.remove_received(token)

if __name__=='__main__':
    run(Path(sys.argv[1]))
