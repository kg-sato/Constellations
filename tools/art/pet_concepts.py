"""Pet concept sheets for the Day 2 sculpted-pet rebuild: one FLUX.1 schnell image per species, generated locally with
ComfyUI (Roblox_Archive/ComfyUI, 127.0.0.1:8188; started here if it is not running). Nothing is uploaded.
    python tools/art/pet_concepts.py [SpeciesId ...] [--seed N] [--variants K]
Writes qa/pets_v2/concepts/<Id>_s<seed>.png (local QA, not committed). The style block follows the Day 2 brief and
References/D_V1_24_Pets/style_target_1-3: sculpted stylized fantasy creatures, chiseled planar facets, metal/matte
contrast, colour-blocked armor, glossy inset eyes, no voxels and no black ink outlines."""
import argparse, json, os, pathlib, subprocess, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "qa" / "pets_v2" / "concepts"
PORTABLE = pathlib.Path(r"C:\Users\kgsat\Documents\Roblox_Archive\ComfyUI\ComfyUI_windows_portable")
URL = "http://127.0.0.1:8188"

STYLE = ("a single stylized fantasy creature figurine for a Roblox pet simulator, sculpted hand-painted 3D game asset, "
         "chiseled planar facets, smooth stylized forms, saturated colour-blocked materials, polished metal accents against "
         "matte surfaces, soft studio lighting, no outlines, no voxels, no cubes, not pixel art")
TIER = {
    "Common": "compact cute chibi body, big glossy inset 3D eyes under sculpted brows, friendly expression",
    "Uncommon": "compact cute chibi body, big glossy inset 3D eyes under sculpted brows, playful expression",
    "Rare": "compact expressive creature, glossy inset 3D eyes under sculpted brows, small ornamental details",
    "Epic": "heroic confident silhouette, glowing neon accent lines, glossy eyes, bold shapes",
    "Legendary": "dynamic heroic pose, ornate armor plates with gold filigree, a crown or halo, glowing eyes, open fanged jaw",
    "Mythic": "dynamic powerful pose, ornate armor plates with gold filigree, a glowing halo, glowing eyes, open fanged jaw",
    "Secret": "dynamic majestic pose, ornate armor plates with gold filigree, a radiant crown and halo, glowing eyes, open fanged jaw",
}
SPECIES = {  # Id: (rarity, body description incl. colours from PetsConfig.Colors)
    "SkyChick": ("Common", "a round fluffy baby chick with sculpted feather tufts, sunny yellow and cream, orange beak and feet"),
    "WindBunny": ("Uncommon", "a small bunny with swept wind-shaped ears and a swirl tail, mint green and white, pink inner ears"),
    "CloudPuppy": ("Rare", "a fluffy puppy made of sculpted cumulus cloud puffs, white and pale sky blue, brown nose"),
    "GoldenRobin": ("Epic", "a proud robin bird with wings spread, amber orange and golden feathers, red-orange chest, neon gold trim"),
    "CloudSlime": ("Common", "a glossy jelly slime blob with a cloud-shaped top, pastel pink to sky blue gradient, white highlights"),
    "PrismFox": ("Uncommon", "a small fox with faceted prism crystal tail and ear tips, coral orange body, aqua crystal accents"),
    "SkyUnicorn": ("Rare", "a small unicorn with a spiral golden horn and a pastel pink flowing mane, white coat"),
    "RainbowPegasus": ("Legendary", "a rearing pegasus with large feathered wings, white coat, pale blue and pink rainbow mane"),
    "SparkWolf": ("Uncommon", "a young wolf with lightning-bolt fur spikes, electric blue and pale blue, yellow spark accents"),
    "ThunderOwl": ("Rare", "a round owl with storm-cloud feather tufts, deep navy feathers, golden eyes ring, cyan lightning marks"),
    "LightningGriffin": ("Epic", "a griffin with eagle head and lion body, spread wings, bright blue feathers, gold beak and claws, neon white trim"),
    "StormDragon": ("Mythic", "a dragon with storm cloud wings, cyan and silver armored scales, yellow lightning horns"),
    "OrbitDrone": ("Uncommon", "a cute round robot drone with a small orbit ring, white shell, cyan glowing eye screen, dark grey joints"),
    "StarHamster": ("Rare", "a chubby hamster in a tiny space helmet with a star badge, orange and cream fur, pale blue visor"),
    "MechaDog": ("Epic", "a robot dog with armored white plates, royal blue joints, cyan glowing visor and neon seams"),
    "AstroCat": ("Mythic", "a cat in an astronaut suit with a glass helmet, dark purple suit, white plates, cyan glowing trims"),
    "AlienJelly": ("Rare", "a translucent see-through glass-like cosmic jellyfish, glowing lime green dome bell lit from inside, cyan glowing rim, flowing sculpted ribbon tentacles, two glossy inset eyes on the bell"),
    "MoonRabbit": ("Epic", "a rabbit with crescent moon ears, pale silver white fur, soft blue shading, gold crescent emblem"),
    "CraterGolem": ("Legendary", "a stone golem made of cratered moon rock with blue crystal veins and a glowing core"),
    "LunarWolf": ("Mythic", "a howling wolf with silver lunar fur, violet night armor, golden crescent crown"),
    "GalaxyShark": ("Epic", "a shark swimming through space, deep purple body with pink nebula fins, white star speckles"),
    "CosmicLion": ("Legendary", "an armored celestial lion in a prowling pose, white and gold body, spiky starlight mane, "
                                 "gold filigree swirls on the armor, violet and pink cosmic accents, glowing eyes"),
    "StarlightPhoenix": ("Mythic", "a phoenix hovering in mid-air with blazing magenta and gold feathered wings spread, flowing tail plumes, no stand, no perch"),
    "NebulaDragon": ("Secret", "a majestic dragon made of purple nebula with golden horns and crown, pink starlight wing membranes"),
}
VIEW = ("three-quarter front view facing the camera, full body visible, centred, plain light grey studio background, "
        "no ground, no text")


def api(path, data=None, timeout=30):
    req = urllib.request.Request(URL + path, data=None if data is None else json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def up():
    try:
        api("/system_stats", timeout=3)
        return True
    except Exception:
        return False


def start():
    if up():
        return
    log = open(PORTABLE.parent / "server.log", "ab")
    subprocess.Popen([str(PORTABLE / "python_embeded" / "python.exe"), "-s", str(PORTABLE / "ComfyUI" / "main.py"),
                      "--windows-standalone-build", "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch"],
                     cwd=PORTABLE, stdout=log, stderr=log, creationflags=0x08000000)
    for _ in range(180):
        if up():
            return
        time.sleep(2)
    raise SystemExit("ComfyUI did not start; see " + str(PORTABLE.parent / "server.log"))


def workflow(prompt, seed):
    return {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "flux1-schnell-Q4_K_S.gguf"}},
        "2": {"class_type": "DualCLIPLoader", "inputs": {"clip_name1": "t5xxl_fp8_e4m3fn.safetensors",
                                                         "clip_name2": "clip_l.safetensors", "type": "flux"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0],
                                                   "latent_image": ["6", 0], "seed": seed, "steps": 4, "cfg": 1.0,
                                                   "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "petv2"}},
    }


def run(prompt, seed, out):
    pid = json.loads(api("/prompt", {"prompt": workflow(prompt, seed)}))["prompt_id"]
    for _ in range(600):
        h = json.loads(api("/history/" + pid))
        if pid in h:
            img = h[pid]["outputs"]["9"]["images"][0]
            data = api("/view?filename=%s&subfolder=%s&type=output" % (img["filename"], img["subfolder"]), timeout=60)
            out.write_bytes(data)
            return out
        time.sleep(1)
    raise RuntimeError("timeout " + pid)


def prompt_for(pid):
    rarity, body = SPECIES[pid]
    return f"{STYLE}. The creature: {body}. {TIER[rarity]}. {VIEW}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--variants", type=int, default=1)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    start()
    for pid in a.ids or list(SPECIES):
        for k in range(a.variants):
            s = a.seed + k
            print(run(prompt_for(pid), s, OUT / f"{pid}_s{s}.png"), flush=True)


if __name__ == "__main__":
    assert len(SPECIES) == 24 and all(r in TIER for r, _ in SPECIES.values())
    main()
