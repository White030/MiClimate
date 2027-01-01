"""Generate a new Rainmeter skin. Refuse to replace installed skins."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
dest=Path(sys.argv[1])
if dest.exists():raise SystemExit('Choose an unused directory')
(dest/'@Resources').mkdir(parents=True)
(dest/'@Resources'/'climate.lua').write_bytes((base/'climate.lua').read_bytes())
ini=f'''[Rainmeter]
Update=10000
AccurateText=1
DynamicWindowSize=1
OnRefreshAction=["{Path(sys.executable).with_name('pythonw.exe')}" -B -E -s "{base/'reader.py'}" "#@#."]
[Metadata]
Name=MiClimate
Version=1.1.0
[Variables]
updated=最后更新
[Listener]
Measure=Script
ScriptFile=#@#climate.lua
[Back]
Meter=Shape
Shape=Rectangle 0,0,294,122 | Fill Color 0,0,0,150 | StrokeWidth 0
Shape2=Line 16,45,278,45 | StrokeWidth 1 | Stroke Color FFFFFF38
'''
def label(k,x,y,text,size=10,align='Left',alpha='BC',font='Microsoft YaHei UI'):
 global ini
 ini+=f'''
[{k}]
Meter=String
Text={text}
X={x}
Y={y}
StringAlign={align}Center
FontFace={font}
FontSize={size}
FontColor=FFFFFF{alpha}
AntiAlias=1
'''
label('Title',16,22,'室内环境',13,alpha='FF')
label('State',278,22,'最后更新  --:--',10,'Right')
for name,x,txt in [('T',16,'温度  /  °C'),('H',158,'湿度  /  %')]:
 label(name+'Label',x,64,txt)
 label(name,x,96,'--',25,alpha='FF',font='Segoe UI')
(dest/'MiClimate.ini').write_text(ini,'utf16')
