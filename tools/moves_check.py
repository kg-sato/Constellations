"""Tries the signature moves (src/client/Pets/Moves, docs/CREATURE_MOVES.md) on this PC, without Studio, with the game's own engine
(Pets/CreatureMoves) and the parts and spots of <Id>.json of the look in the game (or the one after from=).
    python tools/moves_check.py [Id ...]        no Ids = every creature that has a move; the shows of Moves/Top go with the creatures of their rarity
One line each: OK, or what is wrong: a part or a spot the creature does not have, a kind or shape the engine does not know, a time outside
1.5 to 2.8 s, keys out of order, more than 7 effects or about 150 pieces, a broken number. Exit code 1 when one is wrong. How it looks only
tools/beasts_look.py can tell."""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import creature_bones  # noqa: E402
import econ_local as E  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
PETS = ROOT / "src" / "client" / "Pets"
# just enough of Roblox for the engine to run
MOCK = r"""
game={GetService=function() return {IsStudio=function() return false end} end}
local V={} V.__index=function(t,k) if k=="Magnitude" then return math.sqrt(t.X^2+t.Y^2+t.Z^2) elseif k=="Unit" then local m=t.Magnitude return Vector3.new(t.X/m,t.Y/m,t.Z/m) end return V[k] end
Vector3={new=function(x,y,z) return setmetatable({X=x or 0,Y=y or 0,Z=z or 0},V) end}
V.__add=function(a,b) return Vector3.new(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end V.__sub=function(a,b) return Vector3.new(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end V.__unm=function(a) return Vector3.new(-a.X,-a.Y,-a.Z) end
V.__mul=function(a,b) if type(a)=="number" then return b*a elseif type(b)=="number" then return Vector3.new(a.X*b,a.Y*b,a.Z*b) end return Vector3.new(a.X*b.X,a.Y*b.Y,a.Z*b.Z) end V.__div=function(a,b) return Vector3.new(a.X/b,a.Y/b,a.Z/b) end
Vector3.zero,Vector3.one=Vector3.new(),Vector3.new(1,1,1) Vector3.xAxis,Vector3.yAxis,Vector3.zAxis=Vector3.new(1,0,0),Vector3.new(0,1,0),Vector3.new(0,0,1)
Vector2={new=function(x,y) return {X=x,Y=y} end}
local C={} local function mk(p,r) return setmetatable({p=p,r=r},C) end
local function mm(a,b) local o={} for i=0,2 do for j=0,2 do o[i*3+j+1]=a[i*3+1]*b[j+1]+a[i*3+2]*b[j+4]+a[i*3+3]*b[j+7] end end return o end
local function mv(a,v) return Vector3.new(a[1]*v.X+a[2]*v.Y+a[3]*v.Z,a[4]*v.X+a[5]*v.Y+a[6]*v.Z,a[7]*v.X+a[8]*v.Y+a[9]*v.Z) end
local I={1,0,0,0,1,0,0,0,1}
C.__index=function(t,k) if k=="Position" then return t.p elseif k=="LookVector" then return mv(t.r,Vector3.new(0,0,-1)) end return C[k] end
C.__mul=function(a,b) if getmetatable(b)==V then return a.p+mv(a.r,b) end return mk(a.p+mv(a.r,b.p),mm(a.r,b.r)) end
C.__add=function(a,b) return mk(a.p+b,a.r) end
local function rx(a) local c,s=math.cos(a),math.sin(a) return {1,0,0,0,c,-s,0,s,c} end local function ry(a) local c,s=math.cos(a),math.sin(a) return {c,0,s,0,1,0,-s,0,c} end local function rz(a) local c,s=math.cos(a),math.sin(a) return {c,-s,0,s,c,0,0,0,1} end
CFrame={new=function(x,y,z) if type(x)=="table" then return mk(x,I) end return mk(Vector3.new(x,y,z),I) end,Angles=function(x,y,z) return mk(Vector3.new(),mm(mm(rx(x),ry(y)),rz(z))) end,fromEulerAnglesYXZ=function(x,y,z) return mk(Vector3.new(),mm(mm(ry(y),rx(x)),rz(z))) end}
CFrame.identity=CFrame.new()
Color3={new=function(r,g,b) return setmetatable({R=r or 0,G=g or 0,B=b or 0},{__index={Lerp=function(s,o,t) return s end}}) end} Color3.fromRGB=function(r,g,b) return Color3.new(r/255,g/255,b/255) end
local function typ(x) local m=getmetatable(x) return type(x)=="table" and x.R~=nil and "Color3" or type(x) end typeof=typ
ColorSequence={new=function(...) return {...} end} ColorSequenceKeypoint=ColorSequence NumberSequence=ColorSequence NumberSequenceKeypoint=ColorSequence NumberRange=ColorSequence
Enum=setmetatable({},{__index=function(t,k) return setmetatable({},{__index=function(_,q) return k.."."..q end}) end})
local made={} EMIT={}
function inst(c,n) local o={ClassName=c,Name=n or c,ch={},at={}} setmetatable(o,{__index=function(t,k) local f=({IsA=function(s,x) return s.ClassName==x end,GetChildren=function(s) return s.ch end,GetDescendants=function(s) local a={} local function g(q) for _,x in q.ch do table.insert(a,x) g(x) end end g(s) return a end,FindFirstChild=function(s,x) for _,q in s.ch do if q.Name==x then return q end end end,WaitForChild=function(s,x) return s:FindFirstChild(x) or error("wait "..x) end,GetAttribute=function(s,x) return s.at[x] end,Destroy=function(s) s.dead=true end,Emit=function(s,n) table.insert(EMIT,n) end})[k] if f then return f end if k=="WorldPosition" then return rawget(t,"Position") or Vector3.new() end if k=="Position" and rawget(t,"CFrame") then return t.CFrame.p end end,
 __newindex=function(t,k,v) rawset(t,k,v) if k=="Parent" and v then table.insert(v.ch,t) end end}) return o end
Instance={new=function(c) local o=inst(c) rawset(o,"CFrame",CFrame.new()) return o end}
CLOCK=0 os={clock=function() return CLOCK end} warn=function(...) print("WARN",...) end
workspace=inst("Workspace","Workspace") workspace.CurrentCamera={CFrame=CFrame.new(0,5,20)}
MODS={} function require(m) return MODS[m.Name] end
local pets=inst("Folder","Pets") local client=inst("Folder","client") rawset(pets,"Parent",client) local fl=inst("Folder","Flight") fl.Parent=client local fx=inst("ModuleScript","FXKit") fx.Parent=fl
MODS.FXKit={T=setmetatable({},{__index=function(_,k) return "tex_"..k end}),DeviceScale=1,budget=function() return {} end,take=function(_,n) return math.floor(n) end,fade=function() return {} end,emitter=function(p,o) local e=inst("ParticleEmitter") e.Parent=p return e end}
local mf=inst("Folder","Moves") mf.Parent=pets
script=inst("ModuleScript","CreatureMoves") rawset(script,"Parent",pets)
C.PointToObjectSpace=function(s,v) return v-s.p end UDim2={fromScale=function(...) return {...} end}

"""
TRY = r"""
do local m=inst("Model","%(id)s") m.Parent=workspace local rig={parts={},joints={},h=%(high)g,root=1,gait={limbs={}}} SAID={} SHAPE={}
local r=inst("Part","Root") r.Position=Vector3.new() r.Parent=m rig.parts[1]=r
for _,p in {%(parts)s} do local x=inst("Part",p[1]) x.at.Kind=p[3] x.at.JointParent=p[5] x.CFrame=CFrame.new() x.Position=Vector3.new() x.Color=Color3.new(1,1,1) x.Parent=m table.insert(rig.parts,x) table.insert(rig.joints,{i=#rig.parts,motion=p[2],side=if p[4]>=0 then 1 else -1})
 if string.match(p[1],"^Leg") then table.insert(rig.gait.limbs,{hy=4,hz=if string.find(p[1],"F") then -2 else 2,front=string.find(p[1],"F")~=nil}) end end
for _,e in {%(spots)s} do local a=inst("Attachment","Fx_"..e[1]) a.CFrame=CFrame.new(0,3,0) a.Parent=m:FindFirstChild(e[2]) end
local h=M.New(rig,m,"%(name)s")
if not h then print("%(id)s NO MOVE") else
local mv,bad=h.move,{}
if not mv.Any and (mv.Time<1.5 or mv.Time>2.8) then table.insert(bad,"Time "..mv.Time) end
for name,keys in mv.Pose do local last=0 for _,k in keys do if k[1]<last or k[1]>=mv.Time then table.insert(bad,name.." key at "..k[1]) end last=k[1] end end
for _,e in mv.Fx or {} do if not KINDS[e[2]] then table.insert(bad,"no effect "..tostring(e[2])) end local s=e[4] and e[4].Shape if s and not KNOWN[s] then table.insert(bad,"no shape "..s) end if e[1]>=mv.Time then table.insert(bad,"effect at "..e[1]) end end
if #(mv.Fx or {})>7 then table.insert(bad,#mv.Fx.." effects") end
EMIT={} local ok,err=pcall(function() h:Play(true) local n=0 while h.on and n<400 do n+=1 CLOCK+=1/60 h:Step(CLOCK) for _,c in h.turn do for _,v in c.r do assert(v==v and math.abs(v)<=1.0001,"a broken number") end end end assert(not h.on,"it does not end") end)
if not ok then table.insert(bad,tostring(err)) end
for _,s in SAID do table.insert(bad,s) end
local sum=0 for _,e in EMIT do sum+=e end
if sum>150 then table.insert(bad,sum.." pieces") end
print("%(id)s"..(if mv.Any then " (%(name)s)" else ""),if #bad==0 then "OK" else "WRONG: "..table.concat(bad,"; "),string.format("%%.1f s, %%d effects, %%d pieces",mv.Time,#(mv.Fx or {}),sum)) end end
"""


def module(path):
    return re.sub(r"(?m)^export type ", "type ", path.read_text(encoding="utf-8").replace("--!strict", ""))


def main():
    engine = module(PETS / "CreatureMoves.luau")
    files = sorted((PETS / "Moves").glob("*.luau"))
    ids = [a for a in sys.argv[1:] if not a.startswith("from=")] or [m for f in files for m in re.findall(r"(?m)^\t(\w+) = \{", f.read_text(encoding="utf-8"))]
    kinds, shapes = re.findall(r"function KIND\.(\w+)", engine), re.findall(r"(\w+) = \{ T\.", engine)
    code = MOCK + "SAID={} warn=function(...) table.insert(SAID,(...)) end KINDS={%s} KNOWN={%s}\n" % (",".join(k + "=true" for k in kinds), ",".join(s + "=true" for s in shapes))
    for f in files:
        code += f"do local s=inst('ModuleScript','{f.stem}') s.Parent=mf MODS.{f.stem}=(function()\n{module(f)}\nend)() end\n"
    code += "local M=(function()\n" + engine + "\nend)()\n"
    lost = []
    shows = {"Ascended": 0, "Primordial": 0}         # Moves/Top: each is tried on every creature of its rarity, by its name of move
    ids = [i for i in ids if i not in shows]
    starborn = re.findall(r'Id = "(\w+)", Name = "[^"]*", Rarity = "Starborn"', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))   # Like Ascended
    for pet in ids:
        p = creature_bones.look() / (pet + ".json")
        if not p.exists():
            lost.append(pet)
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for name in (pet, *(["Ascended"] if pet in starborn else [d["rarity"]] if d["rarity"] in shows else [])):
            code += TRY % {"id": pet, "name": name, "high": d["game_height"], "spots": ",".join('{"%s","%s"}' % s for s in d["emit_on"].items()),
                           "parts": ",".join('{"%s","%s","%s",%g,"%s"}' % (q["name"], q["motion"], q["kind"], q["pivot_roblox"][0], q["parent"] or "") for q in d["parts"])}
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "moves.luau"
        f.write_text(code, encoding="utf-8")
        r = subprocess.run([str(E.LUAU), str(f)], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip())
    for pet in lost:
        print(pet, "has no finished model")
    if r.returncode:
        print("STOPPED", r.stderr.strip()[:600])
    sys.exit(1 if r.returncode or lost or "WRONG" in r.stdout or "NO MOVE" in r.stdout else 0)


if __name__ == "__main__":
    main()
