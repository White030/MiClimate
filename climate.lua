local root,prev
local function opt(k,n,v) SKIN:Bang('!SetOption',k,n,tostring(v)) end
local function label(k,text)
 opt(k,'Text',text)
 SKIN:Bang('!UpdateMeter',k)
end
local function var(k) return SKIN:GetVariable(k) or k end
local function pulse()
 local f=io.open(root..'pulse','w')
 if f then f:write('1');f:close() end
end
function Initialize()
 root=SKIN:ReplaceVariables('#@#')
 pulse()
end
function Update()
 pulse()
 local f=io.open(root..'climate.dat','r')
 if not f then return 0 end
 local line=f:read('*l') or ''
 f:close()
 local t1,a,t2,b=line:match('^%d+ %a+ (%d+) (%S+) (%d+) (%S+)')
 if not t1 then return 0 end
 local now=os.time()
 local function reading(t,v)
  t,v=tonumber(t),tonumber(v)
  if not v or t<=0 or now-t>86400 then return '--',0 end
  return string.format('%.1f',v),t
 end
 local temp,tt=reading(t1,a)
 local hum,th=reading(t2,b)
 local latest=math.max(tt,th)
 local time=latest>0 and os.date('%H:%M',latest) or '--:--'
 local key=temp..'/'..hum..'/'..time
 if key==prev then return 0 end
 prev=key
 label('T',temp)
 label('H',hum)
 label('State',var('updated')..'  '..time)
 return 1
end
