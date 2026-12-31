"""Tries what goes on round every creature (src/client/Pets/Auras, how to write one: the head of Pets/CreatureAura.luau) on this PC, without
Studio, with the game's own engine and the parts and spots of <Id>.json of the look in the game (or the one after from=).
    python tools/aura_check.py [Id ...]        no Ids = all 135 creatures and the sold ones
One line each: OK with its pieces a second and alive, or what is wrong: a place or glow part it does not have, an unknown kind, shape or
option, more layers than its rarity may have, a light that changes faster than once in 1.6 s, the same mixture twice in one section.
Exit code 1 when one is wrong. How it looks only the game can tell."""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import creature_bones
import moves_check as C

ROOT, PETS = C.ROOT, C.PETS
RARITY = "Common Uncommon Rare Epic Legendary Mythic Sacred Divine Celestial Eternal Cosmic Supreme Secret Ascended Primordial Starborn".split()
MOCK = r"""
C.ToObjectSpace=function(a,b) return b end Random={new=function() return {NextNumber=function(_,a,b) return (a+b)/2 end,NextInteger=function(_,a) return a end} end}
local rs=inst("Folder","ReplicatedStorage") local cf=inst("Folder","Config") cf.Parent=rs local pc=inst("ModuleScript","PetsConfig") pc.Parent=cf
rawset(rs,"IsStudio",function() return false end) game={GetService=function() return rs end} RARE={} MODS.PetsConfig={Get=function(id) return {Rarity=RARE[id]} end,Rarities=TIERS}
MODS.FXKit.tex=function(n) return "tex_"..n end
local cm=inst("ModuleScript","CreatureMoves") cm.Parent=pets local af=inst("Folder","Auras") af.Parent=pets
"""
TRY = r"""
do local m=inst("Model","%(id)s") m.Parent=workspace rawset(m,"GetBoundingBox",function() return CFrame.new(),Vector3.new(4,%(high)g,6) end) rawset(m,"GetPivot",function() return CFrame.new() end) SAID={}
local bad,data={},nil for _,s in SECTION do data=data or s["%(id)s"] end RARE["%(id)s"]="%(rarity)s"
local glow,spot={},{}
for _,p in {%(parts)s} do local x=inst("BasePart",p[1]) x.CFrame=CFrame.new() rawset(x,"Position",Vector3.new()) x.Color=Color3.new(1,1,1) x.Parent=m glow[p[1]]=p[2]=="glow" spot["@"..p[1]]=true end
for _,e in {%(spots)s} do local a=inst("Attachment","Fx_"..e[1]) a.CFrame=CFrame.new(0,3,0) a.Parent=m:FindFirstChild(e[2]) spot[e[1]]=true end
rawset(m,"FindFirstChild",function(s,x) for _,q in s:GetDescendants() do if q.Name==x then return q end end end) spot.Feet=true
if data then
local mix={} if #data>%(most)d or #data<%(least)d then table.insert(bad,#data.." layers") end
for _,x in data do local k,o=x[1],x[3] or {} table.insert(mix,k..(o.Shape or ""))
 if not M.KIND[k] and not M.OTHER[k] then table.insert(bad,"no kind "..tostring(k)) end
 if o.Shape and not M.MORE[o.Shape] and not Moves.SHAPES[o.Shape] then table.insert(bad,"no shape "..o.Shape) end
 if not o.Color then table.insert(bad,k.." has no colour") end
 for n in o do if not OPTION[n] then table.insert(bad,"no option "..n) end end
 if k=="pulse" and (o.Time or 3)<1.6 or k=="arc" and (o.Every or 1.5)<0.8 then table.insert(bad,k.." is too fast") end
 for _,n in if type(x[2])=="table" then x[2] else {x[2]} do if k=="pulse" then if not glow[n] then table.insert(bad,"no glow part "..n) end elseif not (spot[n] or spot[n.."L"] or spot[n.."FL"]) then table.insert(bad,"no place "..n) end end end
table.sort(mix) local key="%(section)s "..table.concat(mix," ") if MIX[key] then table.insert(bad,"the same as "..MIX[key]) end MIX[key]="%(id)s"
local rate,load=0,0 EMIT={}
local ok,err=pcall(function() local a=M.New(m,"%(id)s") a:Set(1) rate,load=a.rate,a.load local b=m:FindFirstChild("Body") for i=1,600 do CLOCK+=1/60 rawset(b,"Position",Vector3.new(i/20,0,0)) a:Step(CLOCK,i>400) end a:Set(0) a:Destroy() end)
if not ok then table.insert(bad,tostring(err)) end
for _,s in SAID do table.insert(bad,s) end
print("%(id)s",if #bad==0 then "OK" else "WRONG: "..table.concat(bad,"; "),string.format("%%d layers, %%.1f a second, %%.0f alive",#data,rate,load)) else print("%(id)s NO AURA") end end
"""


def main():
    code = C.MOCK.replace("script=inst", "TIERS={%s} script=inst" % ",".join("%s={Tier=%d}" % (r, 14 if r == "Starborn" else i + 1) for i, r in enumerate(RARITY))) + MOCK
    code += "SAID={} warn=function(...) table.insert(SAID,(...)) end SECTION={} MIX={}\n"
    code += "OPTION={%s}\n" % ",".join(o + "=true" for o in "Shape Color Size Speed Share Life Grow Fall Cone Way Every N Wide Sag Tex Time Ray".split())
    for f in sorted((PETS / "Auras").glob("*.luau")):
        code += f"do local s=inst('ModuleScript','{f.stem}') s.Parent=af MODS.{f.stem}=(function()\n{C.module(f)}\nend)() table.insert(SECTION,MODS.{f.stem}) end\n"
    code += "Moves=(function()\n" + C.module(PETS / "CreatureMoves.luau") + "\nend)() MODS.CreatureMoves=Moves\n"
    code += "M=(function()\n" + C.module(PETS / "CreatureAura.luau") + "\nend)()\n"
    section, lost, tries, only = "0", [], [], [a for a in sys.argv[1:] if not a.startswith("from=")]
    for line in (ROOT / "docs" / "CREATURES.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].split()[0]
        got = re.match(r"\| (\w+) \| (\w+) \| \w+ \|", line)
        if not got or got[2] not in RARITY or (only and got[1] not in only):
            continue
        p = creature_bones.look() / (got[1] + ".json")
        if not p.exists():
            lost.append(got[1])
            continue
        d, tier = json.loads(p.read_text(encoding="utf-8")), RARITY.index(got[2]) + 1
        tries.append(TRY % {"id": got[1], "rarity": got[2], "section": section, "high": d["game_height"], "most": 1 if tier < 4 else 2 if tier < 8 else 3 if tier < 16 else 5, "least": 1 if tier < 4 else 2,
                            "parts": ",".join('{"%s","%s"}' % (q["name"], q["kind"]) for q in d["parts"]), "spots": ",".join('{"%s","%s"}' % s for s in d["emit_on"].items())})
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "auras.luau"
        f.write_text(code + "\n".join(tries), encoding="utf-8")
        r = subprocess.run([str(C.E.LUAU), str(f)], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip())
    if lost:
        print("no finished model yet:", " ".join(lost))
    if r.returncode:
        print("STOPPED", r.stderr.strip()[:900])
    sys.exit(1 if r.returncode or "WRONG" in r.stdout else 0)


if __name__ == "__main__":
    main()
