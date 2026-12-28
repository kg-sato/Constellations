-- just enough of Roblox (CFrame, Vector3, instances) for the pose code of the pets to run on this PC: tools/gait_film.py
local V={} V.__index=function(t,k) if k=="Magnitude" then return math.sqrt(t.X^2+t.Y^2+t.Z^2) elseif k=="Unit" then local m=t.Magnitude return Vector3.new(t.X/m,t.Y/m,t.Z/m) end return V[k] end
Vector3={new=function(x,y,z) return setmetatable({X=x or 0,Y=y or 0,Z=z or 0},V) end}
V.__add=function(a,b) return Vector3.new(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end V.__sub=function(a,b) return Vector3.new(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end V.__unm=function(a) return Vector3.new(-a.X,-a.Y,-a.Z) end
V.__mul=function(a,b) if type(a)=="number" then return b*a elseif type(b)=="number" then return Vector3.new(a.X*b,a.Y*b,a.Z*b) end return Vector3.new(a.X*b.X,a.Y*b.Y,a.Z*b.Z) end V.__div=function(a,b) return Vector3.new(a.X/b,a.Y/b,a.Z/b) end
Vector3.zero,Vector3.one=Vector3.new(),Vector3.new(1,1,1)
Vector2={new=function(x,y) return {X=x,Y=y} end}
local C={} local function mk(p,r) return setmetatable({p=p,r=r},C) end
local function mm(a,b) local o={} for i=0,2 do for j=0,2 do o[i*3+j+1]=a[i*3+1]*b[j+1]+a[i*3+2]*b[j+4]+a[i*3+3]*b[j+7] end end return o end
local function mv(a,v) return Vector3.new(a[1]*v.X+a[2]*v.Y+a[3]*v.Z,a[4]*v.X+a[5]*v.Y+a[6]*v.Z,a[7]*v.X+a[8]*v.Y+a[9]*v.Z) end
local I={1,0,0,0,1,0,0,0,1}
C.__index=function(t,k) if k=="Position" then return t.p elseif k=="LookVector" then return mv(t.r,Vector3.new(0,0,-1)) end return C[k] end
C.__mul=function(a,b) if getmetatable(b)==V then return a.p+mv(a.r,b) end return mk(a.p+mv(a.r,b.p),mm(a.r,b.r)) end
C.__add=function(a,b) return mk(a.p+b,a.r) end
local function rx(a) local c,s=math.cos(a),math.sin(a) return {1,0,0,0,c,-s,0,s,c} end local function ry(a) local c,s=math.cos(a),math.sin(a) return {c,0,s,0,1,0,-s,0,c} end local function rz(a) local c,s=math.cos(a),math.sin(a) return {c,-s,0,s,c,0,0,0,1} end
CFRAME_FROM=mk CFrame={new=function(x,y,z) if type(x)=="table" then return mk(x,I) end return mk(Vector3.new(x,y,z),I) end,Angles=function(x,y,z) return mk(Vector3.new(),mm(mm(rx(x),ry(y)),rz(z))) end,fromEulerAnglesYXZ=function(x,y,z) return mk(Vector3.new(),mm(mm(ry(y),rx(x)),rz(z))) end}
CFrame.identity=CFrame.new()
Color3={new=function(r,g,b) return setmetatable({R=r or 0,G=g or 0,B=b or 0},{__index={Lerp=function(s,o,t) return s end}}) end} Color3.fromRGB=function(r,g,b) return Color3.new(r/255,g/255,b/255) end
local function typ(x) local m=getmetatable(x) return type(x)=="table" and x.R~=nil and "Color3" or type(x) end typeof=typ
ColorSequence={new=function(...) return {...} end} ColorSequenceKeypoint=ColorSequence NumberSequence=ColorSequence NumberSequenceKeypoint=ColorSequence NumberRange=ColorSequence
Enum=setmetatable({},{__index=function(t,k) return setmetatable({},{__index=function(_,q) return k.."."..q end}) end})
local made={} EMIT={}
function inst(c,n) local o={ClassName=c,Name=n or c,ch={},at={}} setmetatable(o,{__index=function(t,k) local f=({IsA=function(s,x) return s.ClassName==x end,GetChildren=function(s) return s.ch end,GetDescendants=function(s) local a={} local function g(q) for _,x in q.ch do table.insert(a,x) g(x) end end g(s) return a end,FindFirstChild=function(s,x) for _,q in s.ch do if q.Name==x then return q end end end,WaitForChild=function(s,x) return s:FindFirstChild(x) or error("wait "..x) end,GetAttribute=function(s,x) return s.at[x] end,Destroy=function(s) s.dead=true end,Emit=function(s,n) table.insert(EMIT,n) end})[k] if f then return f end if k=="WorldPosition" then return rawget(t,"Position") or Vector3.new() end end,
 __newindex=function(t,k,v) rawset(t,k,v) if k=="Parent" and v then table.insert(v.ch,t) end end}) return o end
Instance={new=function(c) return inst(c) end}
CLOCK=0 os={clock=function() return CLOCK end} warn=function(...) print("WARN",...) end
workspace=inst("Workspace","Workspace") workspace.CurrentCamera={CFrame=CFrame.new(0,5,20)}
MODS={} function require(m) return MODS[m.Name] end
local pets=inst("Folder","Pets") local client=inst("Folder","client") rawset(pets,"Parent",client) local fl=inst("Folder","Flight") fl.Parent=client local fx=inst("ModuleScript","FXKit") fx.Parent=fl
MODS.FXKit={T=setmetatable({},{__index=function(_,k) return "tex_"..k end}),DeviceScale=1,budget=function() return {} end,take=function(_,n) return math.floor(n) end,fade=function() return {} end,emitter=function(p,o) local e=inst("ParticleEmitter") e.Parent=p return e end}
local mf=inst("Folder","Moves") mf.Parent=pets
script=inst("ModuleScript","CreatureMoves") rawset(script,"Parent",pets)
C.PointToObjectSpace=function(s,v) local d=v-s.p local a=s.r return Vector3.new(a[1]*d.X+a[4]*d.Y+a[7]*d.Z,a[2]*d.X+a[5]*d.Y+a[8]*d.Z,a[3]*d.X+a[6]*d.Y+a[9]*d.Z) end C.Inverse=function(s) local a=s.r local t={a[1],a[4],a[7],a[2],a[5],a[8],a[3],a[6],a[9]} return mk(mv(t,-s.p),t) end
do local V=getmetatable(Vector3.new()) V.Dot=V.Dot or function(a,b) return a.X*b.X+a.Y*b.Y+a.Z*b.Z end V.Cross=V.Cross or function(a,b) return Vector3.new(a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X) end end
CFrame.fromAxisAngle=function(u,a) local c,s,t=math.cos(a),math.sin(a),1-math.cos(a) local x,y,z=u.X,u.Y,u.Z return CFRAME_FROM(Vector3.new(),{t*x*x+c,t*x*y-s*z,t*x*z+s*y,t*x*y+s*z,t*y*y+c,t*y*z-s*x,t*x*z-s*y,t*y*z+s*x,t*z*z+c}) end
C.Lerp=function(a,b,t) -- through the axis between them
	local q=a:Inverse()*b local r=q.r local c=math.clamp((r[1]+r[5]+r[9]-1)/2,-1,1) local an=math.acos(c)
	local p=a.p+(b.p-a.p)*t if an<1e-5 then return mk(p,a.r) end
	local s=2*math.sin(an) local ax=if s>1e-6 then Vector3.new((r[8]-r[6])/s,(r[3]-r[7])/s,(r[4]-r[2])/s) else Vector3.new(0,1,0)
	return mk(p,mm(a.r,CFrame.fromAxisAngle(ax,an*t).r)) end
C.VectorToWorldSpace=function(s,v) return mv(s.r,v) end C.VectorToObjectSpace=function(s,v) return s:PointToObjectSpace(v+s.p) end C.ToObjectSpace=function(s,o) return s:Inverse()*o end
C.__sub=function(a,b) return mk(a.p-b,a.r) end C.__eq=function(a,b) return rawequal(a,b) end
do local old=C.__index C.__index=function(t,k) if k=="Rotation" then return mk(Vector3.new(),t.r) elseif k=="RightVector" then return Vector3.new(t.r[1],t.r[4],t.r[7]) elseif k=="UpVector" then return Vector3.new(t.r[2],t.r[5],t.r[8]) end return old(t,k) end end
CFrame.fromMatrix=function(p,x,y,z) z=z or x:Cross(y) return mk(p,{x.X,y.X,z.X,x.Y,y.Y,z.Y,x.Z,y.Z,z.Z}) end CFrame.fromEulerAnglesXYZ=CFrame.Angles
C.ToAxisAngle=function(s) local r=s.r local c=math.clamp((r[1]+r[5]+r[9]-1)/2,-1,1) local an=math.acos(c)
	if an<1e-5 then return Vector3.new(0,1,0),0 end
	if an>3.1405 then local x=math.sqrt(math.max(0,(r[1]+1)/2)) local y=math.sqrt(math.max(0,(r[5]+1)/2)) local z=math.sqrt(math.max(0,(r[9]+1)/2)) if x>=y and x>=z then y=r[2]/(2*x) z=r[3]/(2*x) elseif y>=z then x=r[2]/(2*y) z=r[6]/(2*y) else x=r[3]/(2*z) y=r[6]/(2*z) end return Vector3.new(x,y,z).Unit,an end
	local k=2*math.sin(an) return Vector3.new((r[8]-r[6])/k,(r[3]-r[7])/k,(r[4]-r[2])/k),an end
Vector3.xAxis,Vector3.yAxis,Vector3.zAxis=Vector3.new(1,0,0),Vector3.new(0,1,0),Vector3.new(0,0,1)
Random={new=function(seed) local n=math.floor(seed)%233280 return {NextNumber=function() n=(n*9301+49297)%233280 return n/233280 end} end}
