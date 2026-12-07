"""Day 2 sculpted pets: send the chosen FLUX concept for each species to Studio generate_mesh (image + text hint) and
record the generated asset and tag. Studio inserts each result into Workspace; tools/gates/pet_install.luau then moves
it into ReplicatedStorage.Assets.Pets.
    python tools/art/pet_meshes.py [SpeciesId ...]      -> qa/pets_v2/meshes.json  {id: {tag, assetId, concept}}"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from pet_concepts import SPECIES, TIER  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
CONCEPTS = ROOT / "qa" / "pets_v2" / "concepts"
OUT = ROOT / "qa" / "pets_v2" / "meshes.json"
# concept seed picked per species from qa/pets_v2/concepts_sheet.jpg (clearest silhouette, closest to the brief)
PICK = {"AlienJelly": 12, "AstroCat": 11, "CloudPuppy": 11, "CloudSlime": 12, "CosmicLion": 12, "CraterGolem": 11,
        "GalaxyShark": 11, "GoldenRobin": 12, "LightningGriffin": 12, "LunarWolf": 12, "MechaDog": 12, "MoonRabbit": 11,
        "NebulaDragon": 12, "OrbitDrone": 11, "PrismFox": 11, "RainbowPegasus": 12, "SkyChick": 11, "SkyUnicorn": 12,
        "SparkWolf": 12, "StarHamster": 11, "StarlightPhoenix": 21, "StormDragon": 12, "ThunderOwl": 12, "WindBunny": 12}
HIGH = ("Legendary", "Mythic", "Secret")


def prompt(pid):
    rarity, body = SPECIES[pid]
    return f"{body}, {TIER[rarity]}, stylized sculpted game pet, no base, no pedestal"[:480]


def one(pid):
    """One job at a time: parallel jobs fail with "Unable to generate Model" / "Rate limit exceeded"."""
    r = studio.call("store_image", {"filePath": str(CONCEPTS / f"{pid}_s{PICK[pid]}.png")})
    img = re.search(r"IMAGEID_[A-Za-z0-9_-]+", r).group(0)
    tris = 2000 if SPECIES[pid][0] in HIGH else 1500
    r = studio.call("generate_mesh", {"hintImage": img, "textPrompt": prompt(pid), "maxTriangles": tris,
                                      "segmentation": "none", "size": {"x": 5, "y": 5, "z": 5}, "async": True})
    m = re.search(r'"jobId":"([^"]+)"', r)
    if not m:
        return r
    for _ in range(12):
        r = studio.call("wait_job_finished", {"jobId": m.group(1)})
        if '"Completed"' in r or '"Failed"' in r or "isError\":true" in r:
            break
    return r


def main():
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    ids = [p for p in (sys.argv[1:] or list(PICK)) if p not in done]
    for pid in ids:
        for attempt in range(6):
            r = one(pid)
            tag = re.search(r'"tag":"([^"]+)"', r)
            print(pid, attempt, "ok" if tag else r[-200:], flush=True)
            if tag:
                aid = re.search(r'"publishedAssetId":"(\d+)"', r)
                done[pid] = {"tag": tag.group(1), "assetId": aid.group(1) if aid else None, "concept": PICK[pid]}
                OUT.write_text(json.dumps(done, indent=1))
                break
            time.sleep(90 if "Rate limit" in r or "429" in r else 20)


if __name__ == "__main__":
    assert set(PICK) == set(SPECIES)
    main()
