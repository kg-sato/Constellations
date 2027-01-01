--!strict
-- LoadingScreen (Day 17, owner: "Add a loading screen"): a LocalScript in ReplicatedFirst, so it is up before anything
-- else replicates. It replaces Roblox's default screen and waits until the game is ready: the place loaded, the
-- character, the save (DataLoaded), the client controllers (ClientBootstrap's ClientModules attribute) and the hub's
-- assets (ContentProvider: the HubIsland model and the UI icons). Then it sets the LocalPlayer attribute LoadingReady
-- (FlightClient asks for a new player's intro flight on it), holds behind the block clouds of UI/CloudCover until that
-- flight is in the air (IntroPending / ActiveState), and they tear open onto the game. Never blocks: SKIP shows after
-- SKIP_AFTER seconds and every wait gives up at HARD_TIMEOUT.
-- The look (owner, 2026-12-23: "rework the loading screen and add some tips on the bottom", "I really liked that look of the
-- clouds, for other parts pf the game"): the world of the cloud cover with a golden sun behind it (tools/art/loading_scene.py),
-- two seas of block cloud drifting by and big heaps rolling past along the screen's edges; the sculpted name with its wings
-- ("Keep the title screen text there": it stays up to the end); the launch bar's tube with the percent, its ends in two heaps;
-- a large card with a tip and its picture (owner, 2026-12-26: "add some tips there"), the next one after TIP_TIME or a tap;
-- and the mascot in 3D, the only pet here (owner, 2026-12-27: "remove all other pets except caybara") (owner, 2026-12-27: "have the capybara be the loading screen mascot instead of the user, make it do a
-- orbital type of loop around the game title and jump at the player"): the Angel Capybara, the game's own model. It comes in from
-- far off and circles the name, behind it and in front again, looking at the player as it passes. At 100% it brakes in front,
-- ducks and leaps into the lens, and as it fills it the clouds rush in from the sides and shut over the screen. Its model lies next
-- to this script as ReplicatedFirst.LoadingMascot, so it is there first (tools/loading_mascot.luau copies the pet; run it again
-- when the pet's model changes).
-- It is whole from the first frame on (owner, 2026-12-29: "the loading screens vfx such as cloud and text glow doesnt load fast enough
-- and it looks bad for the first few seconds"): pictures have to be fetched, so until they are here the engine draws the same clouds
-- (SHAPES), the sun, the name, the percent and the tip by itself, each where its picture will be, and the world's pictures fade in
-- together. They come first: ClientBootstrap waits for the attribute LoadingArt with the game's own scripts and pictures. Reduced Motion: no heaps, no leap, the mascot hovers under the name, the tips only fade. Slow
-- devices: no heaps, no edge round the mascot.
-- Every decoration is built and moved inside a pcall: a fault there loses that one piece with a warning, never the
-- screen's waits, LoadingReady or its way out. Laid out in shares of the screen, phone and PC.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local HARD_TIMEOUT = 30 -- s: the loading waits give up by then, whatever is still missing
local SKIP_AFTER = 8 -- s before SKIP shows
local PRELOAD_MAX = 10 -- s the asset preload may hold the screen
local INTRO_HOLD = 8 -- s to wait behind the clouds for a new player's intro flight to take off
local SHUT, MEET = 0.55, 0.26 -- s the clouds take to shut (CloudCover's own time), and s until they meet in the middle
local TIP_TIME, TIP_SLIDE = 5, 0.35 -- s a tip stands, and s it slides in or out
local WHITE = Color3.new(1, 1, 1)
local INK = Color3.fromRGB(14, 28, 96)
local EDGE = Color3.fromRGB(42, 12, 102) -- UITheme.Look.Edge: the outline of the launch bar and of our buttons
-- in the order they matter: they are asked for in this order (all of them are in UIAssetIds too)
local ASSETS: { { string } } = {
	{ "text", "rbxassetid://138824839099041" }, { "wing", "rbxassetid://129272094595907" }, { "sky", "rbxassetid://74008773672351" },
	{ "digits", "rbxassetid://115871925601013" }, { "far", "rbxassetid://122467175237302" }, { "sea", "rbxassetid://88108581395279" },
	{ "heaps", "rbxassetid://120566574958004" }, { "glow", "rbxassetid://112909023624205" }, { "rays", "rbxassetid://125576184350817" },
	{ "tips", "rbxassetid://116426731276324" },
	{ "coin", "rbxassetid://102750784093336" }, { "feather", "rbxassetid://106451520464854" }, { "paw", "rbxassetid://123913850466669" },
	{ "star", "rbxassetid://135006269925868" },
}
-- one at a time on the card, each true of the game as it is (src/shared/Config): { its picture in load_tips (TIPS in
-- tools/art/loading_pets.py), the card's colours, its signs, two rows of at most 24 letters }
local GOLD, BLUE, GREEN = { Color3.fromRGB(255, 200, 62), Color3.fromRGB(236, 112, 24) }, { Color3.fromRGB(72, 190, 255), Color3.fromRGB(34, 84, 226) }, { Color3.fromRGB(104, 222, 92), Color3.fromRGB(12, 142, 96) }
local PINK, VIOLET = { Color3.fromRGB(255, 138, 190), Color3.fromRGB(206, 44, 140) }, { Color3.fromRGB(176, 124, 255), Color3.fromRGB(88, 44, 206) }
local TIPS: { { any } } = {
	{ 0, BLUE, "coin", "Golden rings pay you", "on every flight!" }, { 0, BLUE, "coin", "Rings in a row pay", "more money and luck!" },
	{ 1, VIOLET, "feather", "Better wings fly", "faster and farther!" }, { 2, BLUE, "feather", "Your stamina bar shows", "how far you can fly!" },
	{ 3, VIOLET, "star", "Press Launch on green", "for a perfect start!" }, { 4, VIOLET, "paw", "The farther you fly,", "the rarer the pets!" },
	{ 5, BLUE, "paw", "Every landing lets you", "save a new pet!" }, { 6, PINK, "paw", "Bigger pets earn", "more money!" },
	{ 7, VIOLET, "paw", "Golden and Rainbow pets", "earn way more!" }, { 6, PINK, "paw", "Merge 3 matching pets", "into a bigger one!" },
	{ 8, BLUE, "coin", "Pets in your pen earn", "money all the time!" }, { 9, VIOLET, "star", "You earn money even", "while you are away!" },
	{ 10, GREEN, "star", "Grow the Sky Tree", "to earn more money!" }, { 11, GOLD, "feather", "Train your wings", "to fly even farther!" },
	{ 12, GREEN, "star", "Play longer to open", "more free gifts!" }, { 13, BLUE, "paw", "Come back every day", "for better free pets!" },
	{ 14, VIOLET, "star", "Sky events can make", "pets extra special!" }, { 15, GOLD, "star", "Each new pet in the", "Index earns you more!" },
	{ 5, PINK, "paw", "Put your best pets", "in your pen!" },
}
-- the percent in the name's letters: load_digits (tools/art/title_font.py loading), every cell CELL px high. Character ->
-- { x, width, step to the next in cell heights }; PEN = from the pen back to a cell's left edge. Below them, at { x, width }, are two words
local CELL, PEN = 137, 0.0908
local SKIP, TIP = { 0, 225 }, { 256, 191 }
local DIGITS: { [string]: { number } } = {
	["0"] = { 0, 87, 0.4527 }, ["1"] = { 87, 67, 0.3030 }, ["2"] = { 154, 88, 0.4534 }, ["3"] = { 242, 87, 0.4527 }, ["4"] = { 329, 86, 0.4408 }, ["5"] = { 415, 79, 0.3946 },
	["6"] = { 494, 83, 0.4169 }, ["7"] = { 577, 83, 0.4177 }, ["8"] = { 660, 85, 0.4333 }, ["9"] = { 745, 83, 0.4169 }, ["%"] = { 828, 111, 0.6239 },
}
-- the world, in screen heights. It slides to the left: far things hardly, near ones quickly.
-- The seas: { picture, width, foot, height / width, speed }; four of a kind stand side by side, for the pictures wrap
local SEAS = { { "far", 1.25, 0.885, 256 / 1024, 0.01 }, { "sea", 1.5, 1.13, 352 / 1024, 0.035 } }
-- the near heaps go through a bowl: down the right edge, under the screen's foot and up the left one, so that the mascot, the bar and
-- the tips stay free: { which of the two, place, middle, width, speed }
local HEAPS = { { 2, 0.2, 1.20, 0.91, 0.17 }, { 1, 1.3, 1.23, 0.82, 0.18 }, { 2, 2.35, 1.20, 0.95, 0.17 }, { 1, 3.4, 1.23, 0.87, 0.18 } }
local BOWL, ROLL = 0.3, 13 -- how much higher they are at the edges, and degrees they lean there
-- the two heaps the bar's ends lie in: { which, x from the bar's end outward, y, width }
local NESTS = { { 1, 0.17, 1.11, 0.74 }, { 2, 0.21, 1.11, 0.74 } }
-- the clouds until their pictures are here: tools/art/loading_trace.py, which also says how a plate is written
local SHAPES: { [string]: string } = {
	heap1 = "bbaaf711510e883f6eeb3f6eeba5062909c08683adc5f8a0b5ebc04a3e12e1109a7999ed3c6defad2b0d121106775a83ef3667eab84a4b1781976c3768eb5c84efbbf9c91050f4897d9ae95984f1b4870a1ab18b63b7cfff859ddfb2064010713179f8f5eaf8f5eab2165f10b0f479bdcdefc2d7ff744b4019317c8c3f6eeb3666e8bef67710c14e86f0ede4f0ede4bed6a21100f986c3d2f26994fa89fb451d1181873a69e93a69e9493a3c125117805c85f03f6eed353a351120e88a4775ef4170ed822a4327e2676e4875ec4875ec9758071dd1da6b86a7f686a7f6ad69861701679a799cf34875ed59964a13611a78adc7fdadc7fd6825d31b91d5879cbafc7a9ff8934a081db2938d7096f37096f392ea631e21de8d7195f23f6eeb4149ba19d17e6a7da0f54876ed6724cf11a1628cfbf8effbf8ef6704fb11e10c8cc3d2f3c3d2f348296b0f30f8754f7df16e94f25bc4d511a16d6ff8f5ebf8f5eb5bf4fa11f1216fd7e0f197b8ff8628a52251fa8996b4f96f95f28639881b01ad9083a4f65580ef6ec9e81b61c38a7da0f53f6eeb34597210a1486d87a3ed87a3ed34799510e1026d87a7f54876ee9027671e61b581cbd2e56591fb6329e31aa1b77784a6f63d6ceb5b68d328f24d9391b1f95b85f0ad57eb1cc2747eccd2e2ccd2e2ad58351d31df7ea9bef05380f17bc7b02fc2c1899cbafc799cf47ae4c41681f578eceae4eceae47b04f816d18d78a9c1f5a9c1f557f7851b127c86a2baf5a2baf557d7d91b71d486acc4fb779cf588567323c22b8a9eacdba0c0ff6b28451b123d999cb9fa9cb9fa6ab8881b71b69998b5f96890f348784719121d9e99b1ef99b1ef47d8921971859e94b2f84c7af07256171d326d69c4cee9c4cee972b6561da1ee69c4d5f99bb9fc8885282282907edfe1e6dfe1e68895742301f87ec5d9ffabc5fd8a743419a1f29ef6f5eff6f5ef8a046a1a01859eb9cbf3d2e3ff9b84aa16b1fe61e6e7e8e6e7e89bf4d917119f61dae3f1abc5fc",
	heap2 = "834aba1a21cd6c4674ed3a69e996bb0719b190832f60e64472ec8fda062282397c5581f0557fed4b57c617515e918bacfa82a3f59628fe1c41868d7499f5678ef1ab44660e513868f3eee0f3eee0ab94930e90dc68d3dae9cbdfff5895c514d1d183fbf7ecfbf7ec5895ef15217e83eee7d785aeffb924600f11456df4f0e5f4f0e5b9548a0f50f16dd2dbee9bbafd81d9f018a189763e6deb3e6deba4f4f511c15d87cbd7f1b5d2ff4226d014b14181799ef88faffa5635ce0a90bd97cbd9f383a8fd633af516217888406eeb406eeb4fdac41c21ac77678df03666e942b8b41090f09a89aaf76b92f445b5e21421c19ff7f5eff7f5ef45560e1471689fc1d1f198b8ff60f9ff2662576e628cf4557eed3229050f20fa9689a9f64b79f0c5e9cd14c14684698eed5c85ef5069371811d0807a9df47a9df450696e1871618083a4f55a84f09c75d71d12388bbfcff1bfcff19cc6f22943bc70d8dde7d8dde79d476929e2cd70bed2fd6b93f534081d0f60e478a4bef96f96f58ac83f1db1fa7e8aacfa6f95f3b5ca1717917d7f3365e95781f06baa011ad18175759af44a77edaf167120c23c7fd2dcf0d2dcf0af16ac2141c77fd5deef7ea4fbb8d92f1e31e981628af1628af1aab8e31821e19187a8f787a8f7aa791c188170918aaaf6527eef6559031aa17387618af1618af17077fd2ec2bc8ca5c1fc6d94f378d4bc11718486dddde17aa5ff83e92c20b1f6788aabf74e7aee8627592322e893bacdf8bacdf885b7ad23a24193b0c7f982a4f785d56f1e71f868a0bdfdbbd1fe5f27831fe2967da7bbeea7bbee5f37c920620a7d97b5f97298f4b648491621f58fa6b9eaa6b9eab6088a1681738f92aef2608bf4c4b87b14516e86bfcbe9bfcbe9c4a8a114a12186a4bbf25581f168a6731d123e81cbd4ebcbd4eb68a6ba1d81b081b4cafa9cb9fb90345d1581cd97fcf9f0fcf9f08fe49115d16597dbe1ec92b1f68534681581b46af4f0e4f4f0e485849c15d14b6acdd9f2a1c0ff",
	sea = "7d04d1f3c34c80b2c6e41848cf8d537507e07e7fc6cfe79ab0e74183380c00bf70a1bcf9b3c3eadaa36c0d710e7287a9f7c1c7da49d2eb0e80eb7cbccdf1a7c2fc2322fb0c00c965b3c5f07ca2fb81a3090fa12d92eeedeaeeedea8173310fe0de92bacbef95b0f050b2e90d812e8bf0f0eef0f0ee50a3080db0f08bc9d5efa4bdf329f2e10c311d6df0eee9f0eee92a22fd0c60e36dd9e0ef7ba0f49614180e90e99f99b4f3577fe78f54610880996482a1ed6287e68533f10a20e289aebfe9aebfe995f3c00a608c77a4bbf16b92f09f23b60e70ff69b3c5ef6a91f12c939c0e313992dee1e8799ef62223df0fd15573c9d1e47b9cec6483b50fe13183d0d6e57b99e46cf43915e1607097b3f3547ce4b1c3800cd0d872c8d3eb7ca4fe35b3fc0e61445db7c5e8b7c5e836141f0e90fc5da7bae87b9aea7013900f213593d6dcecd6dcec6fe3b00f60f393b4c5ee7fa1f3bbd3a00cb11191d0d7e8d0d7e8bba3c10ce0d091b1c3ed698debd153a00e311286e1e3e86d89d4a8b3790d21358fdcdfe6dcdfe6a883a20d50e18fa5b9ea87a7f3a7837307307474b8caf48aabf64e13d30e613f7abbc8e8bbc8e86664f009f0ab976488e46488e474b4a21001319086a2ea86a2ea7484ce1040d9907697ea3462dc43a45510412b78a7b9e9a7b9e976154d0e20ce69537ae1305cd52de4e416b14a937293e93360db42d4ec16f1c77482a0eb82a0eb430522175159747797e92653d3a284840de1167d86a3ea86a3eaa284ac0e20c67d648ae96d8de21d54ee0ed0e28e6b8fe82a59d9d8d4ee0ed0e28e648ae84970dba864720c10cc9b99b1ec557de58004560f512769abbce72e63ea28b4590f60de938daaee5d83e652c4160f10ec71a9bdec6188eb84648e0e514a7f9bb1e99bb1e98464bb0e80f07f7c9beb6687e058d4300e40d989a2b9ef5982e82dc43c0d210781b0c1ebb0c1eb2dc45b0d50c88194aded4e78e5c2548111515e7e98b0ec3e6be0b1344311b16091aabcebaabcebb1047111f104918da8ec4a76e6cf14031001579bc4cfebc4cfebced4211041199ba9bdee557fe829f5790c2105755a7ee00d40cf29f6100f2121882452d22452d27325b809a0b27e3d67d91142cd9de59912d18e7c6285e30030c846657d0b90b3874b73dd1f4ed164159a11616e99557bdf557bdf63d5bd11a128994971dc0135c889f5e21651737a2b58d50c3ecbc7f5ae0cd0de85456edc0f40ccd295770bb0b98c5278de1e4dd24fc5a714e12b5a557ade0026c636958c0d01167f5177de5177de3695af0d30cf7f426bdb1041cd4f965013315571204ed1204ed188553b10c0df756185e32755d5a8662312b141731e4dd11e4dd193657310e167776184e26184e293859c112115775177de0c3eccacf53512e16b956d8ee66d8ee6acb560132115955b80e21f4ed17e652011214b956f90e66f90e67e25491160f9956084e31e4ed359555a14318368688ae4688ae459a58514812c68587ee10f41cdbdb51f179188677999e87999e8bdf54217f142677091e6204ed1",
	far = "7d042af3c223809ec2f784b8ff2b34880b10b8628bb8fd82b6ff4203db0a709e8580adfc77a9fbc5f3cc0e90e77a94bafb8ab7fb40033e064056929cbef990b9ff2b33690b10dd7dbfd6f87eadff36234707e06ba1a7c7fab3cff7a9c3590bf0f996bbd4fa9ac1fc55330807106c73a6c6fcafcaf526231f07509387c6d9f4a9c9fb6bc3620e60e2789fc2fe9abffb6842f20a609b5abcd2f69dc1fd7f530f07707698a5c5fda5c4f77d62dc06e06997c1d5f49ec3ff9de3350d50d27d8ab2ff9bc0fa7643410790677d91b8fea8c7f9c6e32b0f50d497a3c7ff9cbff97772e007607b86b6cff8a7c9ffa6031e08809682bdd3f596bdffcd335c0a0099a19cbdf892bbfea2d3480800808aa7c8fd92b9fc99b2c10a00d19ecbdcf495bafdd2a2dd09408587b8d0f5accafaa012c9080080a7bed3f5a2c4ffc392e709508476b3cef98ab4ff97a31709207f64b1cffea2c3fa6cc30308508c9bb2ccf890b9ffca62d609609561bed3f585b1ff8be2e909a09582b5cef7a8c8fbccf3050ac09b85b5d0fc95bcff35e48f08b0938384b4fe83b6ff4a34c00c70c58d7fb1fd87bbff3554220950958d7faefc7caffd49d42a0c00d2937baafb87b8fd39639205806061a8c8fa9ac2fe38a3fb05c05e6aa2c6fc7daefd3313a005c05a7fa5c7fa8ebaff7df3dd0ab0b58b92bafe8dbafd78842607006c7f96c0ff8ab8fd4c63b40cd0a96fa2c6ff8bb7fd2a13a507207268abcbfa8cb7fed5b36b08b09e82b2cdf895beffad43990af0ab97abcafb96c0ffb833ee07c07c8d9fc4fc92bdfc79939a0720757ea8c8fb88b5ff82f3b708206f74a1c5ff89b6fd5a537808f07d769abefba2c8ff87b36c097092809dc0fba8c9f947036508407e71abcafa87b3fe20337a0840795eb7d1f88bb7ff4c735b08b08278bad3f898c1ff60336708407d83b8d2f88db8ff8e33510a50c282bdd5f7bdd5f78e236c0a808d82a8c7faa7c8fa2634d00af0a16b82b5fe85b9ff8064ab09b09b7b8cbbff82b7ff45348507c0877594c0fe85b8ff26c4660aa0928292beff84b6ff82949006406e7b8dbbff82b5ffbcf45508c0b0829fc5fc86b8ff97546c0a60ab609cc3fc80b4ff58b4be1211049084b6fe84b9ff23844206c06b7c9ac3ff83b5fecf748c0fa0e86985b5fe85b9ffa8e4bc0ec0e57884b6fe84b9ffc9749908e085888ab9ff84b7ffc094a0081080748ebcff82b6ffb004be0a50b08188b9ff83b7ff90747410d0f36494befe84b8ffb1a4510c10ba819fc6fc86b8ff70a4bc0d70cf7a8ebcfe7eb5ff8a04770a80c28c96c0ff82b6ffd5e46109e0a76598c0fb83b7ff53b45e0c30a56697c1fd81b4ff6ab41a0d311569afcefaafcefa6ad4330d70e369a6c9fc88b9ffcb04320a80a17499c1fd86b7ffa4f4520b20b28a9ac2fd82b5ffa9f42f0b70f88ba6c9fba6c9fba9e44f0ba0b98b9ac2fd85b7ffd2f4340ab0a768a2c7fd88b8ff9243fb0c20f579aecefaaecefa92541b0c50b679a1c6fc82b4ff5f24350f51336ca7c9faa7c9fa5f54580f80ed6c9cc3fd81b5ff",
}
local PLATE, PLATE_UNIT, PLATE_ROUND = 26, 3000, 0.2
-- the bar is the launch bar's tube (UI/LaunchUI) laid on its side: the same run of colours, lines, light and marker
local RUN = {
	{ 0, Color3.fromRGB(255, 84, 92) }, { 0.16, Color3.fromRGB(255, 104, 78) }, { 0.36, Color3.fromRGB(255, 158, 48) }, { 0.56, Color3.fromRGB(255, 212, 48) },
	{ 0.72, Color3.fromRGB(190, 240, 58) }, { 0.86, Color3.fromRGB(74, 232, 96) }, { 1, Color3.fromRGB(40, 222, 110) },
}
local BAR_Y, BAR_H = 0.914, 0.056 -- the bar's middle and height: above a phone's home bar
local CARD_Y, CARD_H = 0.738, 0.2 -- the tip's card; what stands on it is placed in screen heights from its middle
-- the logo: pieces placed in the 1920-wide render they were cut from (x from its centre), LOGO_Z screen heights a pixel
local LOGO_Z = 0.55 / 1080
local LOGO_TEXT = { -651, 239, 1302, 609 }
local LOGO_WING = { 312, 139, 514, 694 }
-- and its letters in the font every device has, laid over the sculpted ones: { letter, x, y in the picture's 1024 pixels, em, turn }
local LETTER_PX, LETTER_LINE = 1302 / 1024, 1.21 -- the render's pixels in one of the picture's; ems in the font's line
local LETTERS: { { any } } = {
	{ "F", 89.8, 139.5, 174.5, -6.2 }, { "L", 188, 115, 169.4, -7.7 }, { "Y", 293.6, 114.2, 181, -3.7 }, { "&", 441.3, 101.3, 180.6, -0.9 },
	{ "S", 577.5, 101, 179.4, -0.7 }, { "A", 690.4, 101.1, 185.2, 2.4 }, { "V", 818.6, 121.8, 174.8, 5.5 }, { "E", 937.1, 133.3, 165, 8 },
	{ "P", 212.1, 335.1, 280.9, -3.1 }, { "E", 378, 325.7, 280.9, -1.6 }, { "T", 560.6, 329.3, 296.2, 0 }, { "S", 739, 329.4, 280.6, 0.6 }, { "!", 856.2, 336.5, 282, 3.2 },
}
local LOGO_Y, LOGO_MY, LOGO_SX, LOGO_SY = 0.205, 490, 330, 60 -- its middle on the screen; the render's middle row; each wing turns about (SX, SY) from the middle
-- the mascot, in screen heights: the camera sits at the origin and looks down -z; a point at depth d shows at
-- (A/2 + x/d, HY - y/d), as if the page were a window
local HY = 0.5
local STUDS = 29 -- studs a screen height: so big that it stands 0.3 screen heights tall in front and half that behind the name
local DEEP, NEARER = 1.75, 0.5 -- the depth of the orbit's middle (the name's), and how much nearer and farther it goes
local ORBIT_Y, ORBIT_H, TILT = 0.29, 0.185, 0.03 -- its middle, its half height, and how much higher it is on the right
local ROUND, HURRY = 4.6, 1.9 -- s once round, and how much quicker when the load is done
local DUCK, LEAP_T = 0.42, 1.3 -- s it brakes and ducks for before the leap, and s until its face is at the lens
local SUN = -Vector3.new(0.6, 0.7, 0.55).Unit -- its light comes from the clouds' side: the right, above, a little in front
local FACE = -Vector3.new(0.25, 0.4, 1).Unit -- and comes round to its face as it leaps at the camera, or that would be grey
local BEAT_HZ, DOWN, SWEEP, BOB = 1.7, 0.4, 34, 0.35 -- wing beats a second, the share of one they go down, degrees they lie back, studs a beat lifts it
local EDGE_MAX = 4 -- pixels at 1080 lines
local BEHIND = 10 -- its dark copies stand so many times as far off, and are so many times as big
local EDGE_DIRS = { Vector2.new(1, 0), Vector2.new(-1, 0), Vector2.new(0, 1), Vector2.new(0, -1) }

-- a part of the mascot hangs from another by its joint: where = that one * a * its turn * b
type Joint = { part: number, from: number, a: CFrame, b: CFrame, name: string, side: number }
type Rig = { world: WorldModel, parts: { BasePart }, cfs: { CFrame }, joints: { Joint }, lids: { BasePart }, edges: { { BasePart } }, edged: { number } }

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local t0 = os.clock()
local STUDIO = RunService:IsStudio()

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local o: any = Instance.new(class)
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end
local function cl(v: number, a: number?, b: number?): number
	return math.clamp(v, a or 0, b or 1)
end
local function io(k: number): number
	return k * k * (3 - 2 * k)
end
local function back(k: number): number
	return 1 + 2.2 * (k - 1) ^ 3 + 1.2 * (k - 1) ^ 2
end
-- a decoration may fail, the screen may not: the fault is logged and the script goes on
local function safely(what: string, fn: () -> ())
	local ok, err = pcall(fn)
	if not ok then
		warn("[LoadingScreen] " .. what .. " failed: " .. tostring(err))
	end
end

---------------------------------------------------------------------------------------------------------- build
local gui = make("ScreenGui", {
	Name = "LoadingScreen", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.None, DisplayOrder = 1000,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, nil)
local root = make("Frame", { Name = "Root", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BorderSizePixel = 0, Active = true }, gui)
-- until the sky picture arrives: its own colours as a gradient
make("UIGradient", { Rotation = 90, Color = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(6, 50, 188)), ColorSequenceKeypoint.new(0.24, Color3.fromRGB(12, 84, 230)),
	ColorSequenceKeypoint.new(0.46, Color3.fromRGB(32, 130, 255)), ColorSequenceKeypoint.new(0.71, Color3.fromRGB(150, 214, 255)),
	ColorSequenceKeypoint.new(0.84, Color3.fromRGB(74, 142, 246)), ColorSequenceKeypoint.new(1, Color3.fromRGB(26, 76, 204)),
}) }, root)
local ids: { [string]: string } = {}
for _, a in ASSETS do
	ids[a[1]] = a[2]
end
local here: { [string]: number } = {} -- when each picture arrived
local TOGETHER = { "sky", "far", "sea", "heaps", "glow" } -- the world's pictures show together, when the last of them is here: "world"
local inWorld: { [string]: boolean } = {}
for _, n in TOGETHER do
	inWorld[n] = true
end
local pics: { { im: any, name: string, alpha: number, near: boolean } } = {} -- they fade in to alpha as they arrive
local function image(name: string, z: number, parent: Instance?, alpha: number?, near: boolean?): any
	local im = make("ImageLabel", { Name = name, BackgroundTransparency = 1, BorderSizePixel = 0, Image = ids[name], ImageTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = z, Size = UDim2.fromScale(0, 0) }, parent or root)
	table.insert(pics, { im = im, name = name, alpha = alpha or 1, near = near == true })
	return im
end
local sky = image("sky", 1)
sky.Position, sky.Size, sky.ScaleType = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), Enum.ScaleType.Crop
-- the sun's light: rays that turn behind the clouds, a glow on the horizon, the sun itself and a thin veil over the seas
local rays, halo, sun, veil = image("rays", 2, nil, 0.45), image("glow", 2, nil, 0.7), image("glow", 2, nil, 0.95), image("glow", 5, nil, 0.34)
rays.ImageColor3, halo.ImageColor3 = Color3.fromRGB(255, 230, 168), Color3.fromRGB(255, 204, 104)
sun.ImageColor3, veil.ImageColor3 = Color3.fromRGB(255, 246, 214), Color3.fromRGB(255, 236, 206)
local seas: { { any } } = {}
for i, s in SEAS do
	seas[i] = {}
	for k = 1, 4 do
		seas[i][k] = image(s[1] :: string, 2 + i)
	end
end
local heaps: { any } = {}
for i, h in HEAPS do
	local im = image("heaps", 9, nil, 1, true)
	im.ImageRectOffset, im.ImageRectSize = Vector2.new((h[1] - 1) * 512, 0), Vector2.new(512, 512)
	heaps[i] = im
end
local nests: { any } = {}
for i, n in NESTS do
	nests[i] = image("heaps", 30)
	nests[i].ImageRectOffset, nests[i].ImageRectSize = Vector2.new((n[1] - 1) * 512, 0), Vector2.new(512, 512)
end
-- the same clouds in the engine's own plates, on the picture's label, so they lie, move and lean as it does. ratio = its width / height
local drawn: { { holder: any, plates: { any }, near: boolean } } = {}
local function draw(im: any, shape: string, ratio: number, near: boolean?)
	local holder = make("Frame", { Name = "Drawn", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, im)
	local plates, s = {}, SHAPES[shape] or ""
	for at = 1, #s, PLATE do
		local function n(from: number, to: number): number
			return tonumber(string.sub(s, at + from, at + to), 16) :: number
		end
		local f = make("Frame", {
			BorderSizePixel = 0, BackgroundColor3 = WHITE, AnchorPoint = Vector2.new(0.5, 0.5), Rotation = (n(12, 13) - 128) / 4,
			Position = UDim2.fromScale((n(0, 2) - 500) / PLATE_UNIT, (n(3, 5) - 500) / PLATE_UNIT * ratio), Size = UDim2.fromScale(n(6, 8) / PLATE_UNIT, n(9, 11) / PLATE_UNIT * ratio),
		}, holder)
		make("UICorner", { CornerRadius = UDim.new(PLATE_ROUND, 0) }, f)
		make("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(n(14, 15), n(16, 17), n(18, 19)), Color3.fromRGB(n(20, 21), n(22, 23), n(24, 25))) }, f)
		table.insert(plates, f)
	end
	table.insert(drawn, { holder = holder, plates = plates, near = near == true })
end
-- only those that can be seen before the pictures come: the seas' fourth pieces and the fourth heap are off the screen for longer
for i, n in { 2, 3 } do
	for k = 1, n do
		draw(seas[i][k], if i == 1 then "far" else "sea", if i == 1 then 4 else 1024 / 352)
	end
end
for i = 1, 3 do
	draw(heaps[i], "heap" .. HEAPS[i][1], 1, true)
end
for i, n in NESTS do
	draw(nests[i], "heap" .. n[1], 1)
end
-- and its light: the sky's warm air and its bright middle, and a soft blob in the place of each glow: { on, x, y, width, height, blur, colour, alpha }
local blobs: { { im: any, shade: any, alpha: number, blur: number } } = {}
for _, b in {
	{ sky, 0.68, 0.64, 0.4, 0.05, 0.26, Color3.fromRGB(255, 226, 190), 0.75 }, { sky, 0.68, 0.64, 0.13, 0.06, 0.2, Color3.fromRGB(255, 212, 132), 0.9 },
	{ halo, 0.5, 0.5, 0.34, 0.34, 0.3, halo.ImageColor3, 0.7 }, { sun, 0.5, 0.5, 0.3, 0.3, 0.3, sun.ImageColor3, 0.95 }, { veil, 0.5, 0.5, 0.34, 0.34, 0.3, veil.ImageColor3, 0.34 },
} :: { { any } } do
	local f = make("Frame", { Name = "Drawn", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(b[2], b[3]), Size = UDim2.fromScale(b[4], b[5]) }, b[1])
	make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, f)
	table.insert(blobs, { im = f, shade = make("UIShadow", { Color = b[7], Transparency = 1 - b[8], Offset = UDim2.new() }, f), alpha = b[8], blur = b[6] })
end
-- the mascot: one ViewportFrame, with four copies of it in ink behind it in the same world, shifted a little, for its dark edge:
-- the engine makes the pictures of several ViewportFrames in different frames, so an edge in frames of its own trailed behind
-- the mascot (2026-12-27). It covers the mascot and not the page: in a viewport as wide as the page the engine drew it in double
-- pixels (2026-12-23). Behind the name, in front of it, over everything
local FLY_Z, FLY_FRONT, FLY_TOP = 6, 12, 40
local view = make("ViewportFrame", {
	Name = "Flyer", BackgroundTransparency = 1, BorderSizePixel = 0, Visible = false, ZIndex = FLY_Z,
	Ambient = Color3.fromRGB(164, 184, 238), LightColor = Color3.fromRGB(255, 232, 186), LightDirection = SUN,
}, root)
local cam = make("Camera", {}, view)
view.CurrentCamera = cam
-- the logo: the wings behind (the left one is the picture mirrored), the name in front
local logo = make("Frame", { Name = "Logo", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 10 }, root)
local wings: { { pivot: any, img: any, m: number } } = {}
for _, m in { 1, -1 } do
	local pivot = make("Frame", { Name = "WingPivot", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 10 }, logo)
	local img = image("wing", 10, pivot)
	img.AnchorPoint = Vector2.zero
	if m < 0 then -- a negative rect width mirrors the picture
		img.ImageRectOffset, img.ImageRectSize = Vector2.new(514, 0), Vector2.new(-514, 694)
	end
	table.insert(wings, { pivot = pivot, img = img, m = m })
end
local title = image("text", 11, logo)
title.AnchorPoint = Vector2.zero
-- until its picture is here, which a slow phone may wait seconds for: words in a font every device has, made like the sculpted ones
-- (1 the ink round them, 2 their side, 3 their face) and in their places and sizes, so they only turn sculpted where they stand.
-- A label writes 100 pixels high at most: a UIScale takes them there
type Cut = { label: any, scale: any, stroke: any, layer: number }
local COLD = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(120, 208, 255), Color3.fromRGB(26, 78, 196) }
local GILT = { Color3.fromRGB(255, 226, 80), Color3.fromRGB(255, 142, 50), Color3.fromRGB(196, 74, 18) }
local PALE = { Color3.fromRGB(255, 255, 255), Color3.fromRGB(206, 224, 255), Color3.fromRGB(74, 104, 190) }
local function carve(parent: any, text: string, look: { Color3 }, z: number, turned: number?): { Cut }
	local cuts = {}
	for layer = 1, 3 do
		local l = make("TextLabel", {
			Name = "Words", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(640, 100), Font = Enum.Font.FredokaOne,
			Text = text, TextSize = 100, TextColor3 = if layer == 3 then WHITE else look[3], Rotation = turned or 0, ZIndex = z + layer,
		}, parent)
		if layer == 3 then
			make("UIGradient", { Rotation = 90, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, look[1]), ColorSequenceKeypoint.new(0.35, look[1]), ColorSequenceKeypoint.new(0.8, look[2]), ColorSequenceKeypoint.new(1, look[2]) }) }, l)
		end
		cuts[layer] = {
			label = l, scale = make("UIScale", {}, l), layer = layer,
			stroke = if layer < 3 then make("UIStroke", { Color = INK, LineJoinMode = Enum.LineJoinMode.Round }, l) else nil,
		}
	end
	return cuts
end
-- tall = the line's height in screen heights, H = the screen's
local function sizeCut(c: Cut, tall: number, H: number)
	c.scale.Scale = math.min(4, tall * H / 100) -- past 4 the engine draws no sharper letters
	if c.stroke then
		c.stroke.Thickness = math.max(2, 0.032 * tall * H) / c.scale.Scale -- the UIScale takes the stroke along
	end
end
local words = make("Frame", { Name = "Words", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 10 }, logo)
local standIn: { { cuts: { Cut }, x: number, y: number, tall: number } } = {}
for i, l in LETTERS do
	table.insert(standIn, { cuts = carve(words, l[1], if i <= 8 then COLD else GILT, 1, l[5]), x = l[2] * LETTER_PX, y = l[3] * LETTER_PX, tall = l[4] * LETTER_LINE * LETTER_PX * LOGO_Z })
end
-- the bar: the launch bar's tube on its side. Everything in it is placed in shares of the tube
local bar = make("Frame", { Name = "Bar", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 20 }, root)
local function piece(name: string, z: number, color: Color3, alpha: number, round: number?): any
	local f = make("Frame", { Name = name, BackgroundColor3 = color, BackgroundTransparency = 1 - alpha, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = z }, bar)
	if round then
		make("UICorner", { CornerRadius = UDim.new(round, 0) }, f)
	end
	return f
end
local function outline(f: any, color: Color3, where: Enum.BorderStrokePosition): any
	return make("UIStroke", { Color = color, ApplyStrokeMode = Enum.ApplyStrokeMode.Border, BorderStrokePosition = where }, f)
end
local tube = piece("Tube", 21, WHITE, 1, 0.27)
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(36, 16, 98), Color3.fromRGB(68, 36, 168)) }, tube)
make("UIShadow", { Color = EDGE, Transparency = 0.53 }, tube)
local tubeEdge = outline(tube, EDGE, Enum.BorderStrokePosition.Outer)
local fill = piece("Fill", 22, WHITE, 1, 0.27)
local fillRun = make("UIGradient", {}, fill)
local under = piece("Under", 23, Color3.fromRGB(60, 10, 60), 1, 0.27) -- its shaded side
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 1), NumberSequenceKeypoint.new(0.78, 0.89), NumberSequenceKeypoint.new(1, 0.72) }) }, under)
local lines: { any } = {}
for i = 1, 4 do
	lines[i] = { light = piece("LineLight", 24, WHITE, 0.35), dark = piece("Line", 24, EDGE, 0.92) }
end
local streak = piece("Streak", 25, WHITE, 0.47, 0.5)
local rim = piece("Rim", 26, WHITE, 0, 0.26)
local rimLine = outline(rim, WHITE, Enum.BorderStrokePosition.Inner)
rimLine.Transparency = 0.49
local beam = piece("Beam", 26, WHITE, 0.55, 0.27) -- the marker lights the tube about it, in the tube's own shape
local beamRun = make("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.44, 1), NumberSequenceKeypoint.new(0.49, 0.45), NumberSequenceKeypoint.new(0.51, 0.45), NumberSequenceKeypoint.new(0.56, 1), NumberSequenceKeypoint.new(1, 1) }) }, beam)
local marker = piece("Marker", 27, WHITE, 1, 0.5) -- all of it stays inside the tube's border, as the launch bar's does
local markerRun = make("UIGradient", { Rotation = 90 }, marker)
local markerEdge = outline(marker, EDGE, Enum.BorderStrokePosition.Outer)
local shine = make("Frame", { Name = "Shine", BackgroundColor3 = WHITE, BackgroundTransparency = 0.41, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.36, 0.32), Size = UDim2.fromScale(0.3, 0.4), ZIndex = 28 }, marker)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, shine)
local percent = make("Frame", { Name = "Percent", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 29 }, bar) -- a square, one cell high
local letters = {}
for i = 1, 4 do
	letters[i] = image("digits", 29, percent)
	letters[i].AnchorPoint, letters[i].Visible = Vector2.zero, false
end
local percentCuts: { Cut }? = carve(percent, "", PALE, 29) -- until its picture is here
local written = -1
local function writePercent(n: number)
	if n == written then
		return
	end
	written = n
	local word, x = n .. "%", 0.5
	for _, c in percentCuts or {} do
		c.label.Text = word
	end
	for ch in string.gmatch(word, ".") do
		x -= DIGITS[ch][3] / 2
	end
	for i, im in letters do
		local d = DIGITS[string.sub(word, i, i)]
		im.Visible = d ~= nil
		if d then
			im.ImageRectOffset, im.ImageRectSize = Vector2.new(d[1], 0), Vector2.new(d[2], CELL)
			im.Position, im.Size = UDim2.fromScale(x - PEN, 0), UDim2.fromScale(d[2] / CELL, 1)
			x += d[3]
		end
	end
end
local skip = make("TextButton", {
	Name = "Skip", AnchorPoint = Vector2.new(0.5, 0.5), Text = "",
	BackgroundColor3 = INK, BackgroundTransparency = 0.2, AutoButtonColor = true, Visible = false, ZIndex = 45,
}, root)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, skip)
-- on a phone the button is small, or it would lie over the name: this one, unseen, is big enough for a thumb
local thumb = make("TextButton", { Name = "Thumb", BackgroundTransparency = 1, Text = "", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Visible = false, ZIndex = 47 }, skip)
make("ImageLabel", {
	Name = "Word", BackgroundTransparency = 1, Image = ids.digits, ImageRectOffset = Vector2.new(SKIP[1], CELL), ImageRectSize = Vector2.new(SKIP[2], CELL),
	AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(SKIP[2] / CELL * 0.86 / 3, 0.86), ZIndex = 46,
}, skip)
-- the tip's card: a dark side under it, its ground with rows of a sign, an edge, and on it the word TIP and one tip at a time
local card = make("Frame", { Name = "TipCard", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 32 }, root)
local function sheet(class: string, name: string, z: number, props: { [string]: any }): any
	local f = make(class, { Name = name, BackgroundColor3 = WHITE, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = z }, card)
	for k, v in props do
		f[k] = v
	end
	make("UICorner", { CornerRadius = UDim.new(0.2, 0) }, f)
	return f
end
local side = sheet("Frame", "Side", 32, { Position = UDim2.fromScale(0.5, 0.56) })
local sideEdge = outline(side, INK, Enum.BorderStrokePosition.Outer)
make("UIShadow", { Color = INK, Transparency = 0.5 }, side)
local face = sheet("CanvasGroup", "Face", 33, {})
local ground = make("Frame", { Name = "Ground", BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 1 }, face)
local groundRun = make("UIGradient", { Rotation = 90 }, ground)
local signs = make("ImageLabel", { Name = "Signs", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ScaleType = Enum.ScaleType.Tile, ImageTransparency = 1, ZIndex = 2 }, face)
local cardEdge = outline(sheet("Frame", "Edge", 34, { BackgroundTransparency = 1 }), INK, Enum.BorderStrokePosition.Outer)
local cardRim = outline(sheet("Frame", "Rim", 34, { BackgroundTransparency = 1 }), WHITE, Enum.BorderStrokePosition.Inner)
cardRim.Transparency = 0.45
local word = image("digits", 38, card)
word.Name, word.ImageRectOffset, word.ImageRectSize, word.Rotation = "Word", Vector2.new(TIP[1], CELL), Vector2.new(TIP[2], CELL), -4
local wordCuts: { Cut }? = carve(card, "TIP", GILT, 37, -4)
local markCuts: { Cut }? = carve(card, "!", GILT, 36, 8) -- in the place of the tip's picture
local picture = make("ImageLabel", { Name = "Picture", BackgroundTransparency = 1, Image = ids.tips, ImageRectSize = Vector2.new(256, 256), ImageTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 37 }, card)
-- the way out without the clouds, if their module is missing: a sheet of sky over everything (see-through until then)
local cover = make("Frame", { Name = "Cover", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(118, 186, 255), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 50 }, gui)

player:SetAttribute("LoadingArt", false) -- true: the pictures of the first look are here, now the game may ask for its own
gui.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()

for _, a in ASSETS do
	task.spawn(function()
		local im = Instance.new("ImageLabel") -- asked with a label: an id alone answers Failure
		im.Image = a[2]
		pcall(function()
			ContentProvider:PreloadAsync({ im })
		end)
		while STUDIO and workspace:GetAttribute("QALoadingBare") do -- a test: how it looks while no picture has come (tools/loading_shot.py --bare)
			task.wait(0.1)
		end
		here[a[1]] = os.clock()
		local all = true
		for _, n in TOGETHER do
			all = all and here[n] ~= nil
		end
		here.world = here.world or if all then os.clock() else nil
		if here.world and here.text and here.wing and here.digits then
			player:SetAttribute("LoadingArt", true)
		end
		if STUDIO then -- when each came, for tools/loading_shot.py
			player:SetAttribute("QALoadTimes", (player:GetAttribute("QALoadTimes") or "") .. string.format("%s %.2f  ", a[1], os.clock() - t0))
		end
	end)
end

---------------------------------------------------------------------------------------------------------- the mascot
-- a copy of the pet to pose by hand: each part turns about its Joint, on the part JointParent names (tools/beasts_install.py)
local function rigOf(model: Model, world: WorldModel): Rig
	local c = model:Clone()
	local root = c:FindFirstChild("Root") :: BasePart
	local rig: Rig = { world = world, parts = { root }, cfs = { CFrame.identity }, joints = {}, lids = {}, edges = {}, edged = {} }
	local index: { [string]: number } = { Root = 1 }
	local grew = true
	while grew do -- a part comes after the one it hangs from
		grew = false
		for _, p in c:GetChildren() do
			local up = p:GetAttribute("JointParent") or "Root"
			if p:IsA("BasePart") and not index[p.Name] and index[up] then
				local from = rig.parts[index[up]]
				local joint = p:FindFirstChild("Joint") :: Attachment
				local at = CFrame.new(joint.WorldPosition)
				table.insert(rig.parts, p)
				index[p.Name] = #rig.parts
				table.insert(rig.joints, {
					part = #rig.parts, from = index[up], a = from.CFrame:Inverse() * at, b = at:Inverse() * p.CFrame,
					name = p.Name, side = if string.match(p.Name, "L$") then -1 else 1,
				})
				if string.match(p.Name, "^Lid") then
					table.insert(rig.lids, p)
				end
				grew = true
			end
		end
	end
	c.Parent = world
	for k, p in rig.parts do -- what lies on a larger part or glows has no edge of its own: the boss has 33,000 triangles, and there are four of these copies
		if not (string.match(p.Name, "Glow$") or string.match(p.Name, "Face$") or string.match(p.Name, "^Eye") or string.match(p.Name, "^Lid") or p.Name == "Root") then
			table.insert(rig.edged, k)
		end
	end
	for i = 1, #EDGE_DIRS do
		rig.edges[i] = {}
		for n, k in rig.edged do
			local e = rig.parts[k]:Clone()
			e.Size *= BEHIND
			e.Color, e.Material = INK, Enum.Material.SmoothPlastic
			if e:IsA("MeshPart") then
				e.TextureID = "" -- it hides the colour
			end
			e.Parent = world
			rig.edges[i][n] = e
		end
	end
	return rig
end

-- the turns of its joints this frame, in degrees (fly() sets them): how far the wings are lifted and swept back; the fore and the hind
-- legs forward, and how they bend; the head
local WING, FORE, HIND, KNEE, HEAD = 0, 0, 0, 0, Vector3.zero
local LAG = { 0, 0 } -- where the second and the third pair of wings are: they follow the first
local function turnOf(j: Joint, t: number): CFrame
	local n, s = j.name, j.side
	local pair = string.match(n, "^Wing(%d?)[LR]$")
	if pair then -- it has three pairs (the boss, 2026-12-31): each one behind beats a moment later and not so far
		local k = (tonumber(pair) or 1) - 1
		return CFrame.Angles(0, 0, s * math.rad(if k == 0 then WING else LAG[k] * (1 - 0.12 * k))) * CFrame.Angles(0, -s * math.rad(SWEEP), 0)
	elseif string.match(n, "^Leg") then
		return CFrame.Angles(math.rad((if string.match(n, "F") then FORE else HIND) + 9 * math.sin(t * 7 + s * 1.3)), 0, 0)
	elseif string.match(n, "^Shin") then
		return CFrame.Angles(math.rad(KNEE), 0, 0)
	elseif n == "Head" then
		return CFrame.Angles(0, math.rad(HEAD.Y), 0) * CFrame.Angles(math.rad(HEAD.X), 0, math.rad(HEAD.Z))
	elseif n == "EarL" or n == "EarR" then
		return CFrame.Angles(math.rad(-14 + 8 * math.sin(t * 9 + s)), 0, 0) -- the wind of its flight
	elseif n == "Halo" then
		return CFrame.Angles(0, t * 1.4, 0)
	end
	return CFrame.identity
end
-- where every part is this frame, and the dark copies: seen from the camera (the origin) as big as it, e studs aside
local function pose(rig: Rig, rootCF: CFrame, t: number, e: number)
	local cfs = rig.cfs
	cfs[1] = rootCF
	for _, j in rig.joints do
		cfs[j.part] = cfs[j.from] * j.a * turnOf(j, t) * j.b
	end
	rig.world:BulkMoveTo(rig.parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	for i, copy in rig.edges do
		local aside = Vector3.new(EDGE_DIRS[i].X, EDGE_DIRS[i].Y, 0) * e
		local far = {}
		for n, k in rig.edged do
			far[n] = cfs[k] + cfs[k].Position * (BEHIND - 1) + aside * BEHIND
		end
		rig.world:BulkMoveTo(copy, far, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- the mascot, its middle (from its root, between its feet) and how far a wing tip gets from there
local mascot: Rig? = nil
local centre, reach = Vector3.zero, 6
local faceAt = Vector3.zero -- from its middle to its head's: what the lens sees at the end of the leap
local flyAt: number? = nil -- when it started coming in
local function buildMascot(model: Model)
	local rig = rigOf(model, make("WorldModel", {}, view))
	mascot = rig
	local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
	for _, p in rig.parts do
		lo, hi = lo:Min(p.Position - p.Size / 2), hi:Max(p.Position + p.Size / 2)
	end
	centre, reach = (lo + hi) / 2, (hi - lo).Magnitude / 2 + 1
	for _, p in rig.parts do
		if p.Name == "Head" then
			faceAt = p.Position - centre
		end
	end
	flyAt = os.clock()
end

-- it comes once its meshes are here, or it would come in piece by piece
task.spawn(function()
	local model = ReplicatedFirst:WaitForChild("LoadingMascot", HARD_TIMEOUT)
	if not model then
		return
	end
	pcall(function()
		ContentProvider:PreloadAsync({ model })
	end)
	safely("mascot", function()
		buildMascot(model :: Model)
	end)
end)

---------------------------------------------------------------------------------------------------------- its flight
local A = 16 / 9
local function world(sx: number, sy: number, d: number): Vector3
	return Vector3.new((sx - A / 2) * d, (HY - sy) * d, -d)
end
-- its place at turn (radians since the left end): to the right in front of the name, back to the left behind it
local function orbit(turn: number): Vector3
	local side, front = -math.cos(turn), math.sin(turn)
	local wide = math.clamp(A / 2 - 0.33, 0.56, 0.64) -- clear of the name's wings where it goes from behind to in front
	return world(A / 2 + wide * side, ORBIT_Y + ORBIT_H * front - TILT * side, DEEP - NEARER * front)
end
-- how it faces there: along its way, leaning a little into the turn
local function facing(turn: number): CFrame
	local h = (orbit(turn + 0.02) - orbit(turn - 0.02)).Unit
	local r0 = h:Cross(Vector3.yAxis).Unit
	local u0 = r0:Cross(h)
	local lean = 0.26 -- it always turns left
	return CFrame.fromMatrix(Vector3.zero, r0 * math.cos(lean) + u0 * math.sin(lean), u0 * math.cos(lean) - r0 * math.sin(lean), -h)
end

local calm, slow, still = false, false, 0 -- Reduced Motion; most frames come late; 1 = the heaps are gone for either of them
local function arrived(name: string, now: number): number
	name = if inWorld[name] then "world" else name
	return if here[name] then io(cl((now - here[name]) / (if name == "text" then 0.1 else 0.4))) else 0
end

local function placeWorld(t: number, now: number, H: number)
	local wide = math.max(A, 16 / 9)
	local sx, sy = 0.5 + 0.18 * wide / A, 0.5 + 0.14 * wide * 9 / 16 -- where the sky picture has its sun
	local swell = 1 + 0.05 * math.sin(t * 0.8)
	rays.Position, rays.Size, rays.Rotation = UDim2.fromScale(sx, sy), UDim2.fromScale(1.9 / A, 1.9), if calm then 0 else 4 * t
	halo.Position, halo.Size = UDim2.fromScale(sx, sy - 0.01), UDim2.fromScale(0.95 * swell / A, 0.46 * swell)
	sun.Position, sun.Size = UDim2.fromScale(sx, sy), UDim2.fromScale(0.34 * swell / A, 0.34 * swell)
	veil.Position, veil.Size = UDim2.fromScale(sx, sy + 0.04), UDim2.fromScale(1.3 / A, 0.42)
	for i, s in SEAS do
		local w, foot, h = s[2] :: number, s[3] :: number, (s[2] :: number) * (s[4] :: number)
		local from = -((t * (s[5] :: number) + 0.6 * (i - 1)) % w)
		for k, im in seas[i] do
			im.Position, im.Size = UDim2.fromScale((from + (k - 0.5) * w) / A, foot - h / 2), UDim2.fromScale(w / A + 2 / (A * H), h) -- 2 pixels over the next one
		end
	end
	for i, im in heaps do
		local h = HEAPS[i]
		local span = A + 2.6
		local x = (h[2] + 1.3 - t * h[5]) % span - 1.3
		local q = 2 * x / A - 1 -- -1 at the left edge, 1 at the right one
		im.Position = UDim2.fromScale(x / A, h[3] - BOWL * math.min(1.3, math.abs(q)) ^ 2.2 + 0.014 * math.sin(t * 1.1 + i * 1.9))
		im.Size, im.Rotation = UDim2.fromScale(h[4] / A, h[4]), -ROLL * q + 2.5 * math.sin(t * 0.9 + i * 1.3)
	end
end

local function barWide(): number
	return math.min(0.98, A * 0.56)
end
local function placeNests(t: number, F: number)
	for i, n in NESTS do
		local m = if i == 1 then -1 else 1
		nests[i].Position = UDim2.fromScale((A / 2 + m * (barWide() / 2 + (n[2] :: number))) / A,
			(n[3] :: number) + 0.3 * io(cl(F / 0.8)) + (if calm then 0 else 0.006 * math.sin(t * 1.1 + i * 2)))
		nests[i].Size = UDim2.fromScale((n[4] :: number) / A, n[4] :: number)
	end
end

local function placeLogo(t: number, now: number)
	local c = if here.text then now - here.text else -1
	local z = LOGO_Z * (1 + 0.010 * math.sin(t * 1.9))
	local cx, cy = A / 2, LOGO_Y - 0.5 * (1 - back(if calm then 1 else cl(t / 0.5))) + 0.004 * math.sin(t * 1.9 + 1) -- it drops in from above
	local open = back(cl((c - 0.35) / 0.6))
	local beat = (1 - open) * 0.9 + 0.055 * math.sin(t * 2.6)
	title.Position = UDim2.fromScale((cx + LOGO_TEXT[1] * z) / A, cy + (LOGO_TEXT[2] - LOGO_MY) * z)
	title.Size = UDim2.fromScale(LOGO_TEXT[3] * z / A, LOGO_TEXT[4] * z)
	local wx, wy, ww, wh = LOGO_WING[1], LOGO_WING[2], LOGO_WING[3], LOGO_WING[4]
	local sx = 0.55 + 0.45 * open
	local R = (ww + wh) * z -- the pivot frame: centred on the joint, wide enough to hold the wing
	for _, w in wings do
		w.pivot.Position = UDim2.fromScale((cx + w.m * LOGO_SX * z) / A, cy + LOGO_SY * z)
		w.pivot.Size = UDim2.fromScale(2 * R / A, 2 * R)
		w.pivot.Rotation = math.deg(beat) * w.m
		local left = if w.m > 0 then (wx - LOGO_SX) * z * sx else -(wx - LOGO_SX + ww) * z * sx
		w.img.Position = UDim2.fromScale((R + left) / (2 * R), (R + (wy - LOGO_MY - LOGO_SY) * z) / (2 * R))
		w.img.Size = UDim2.fromScale(ww * z * sx / (2 * R), wh * z / (2 * R))
	end
	words.Visible = c < 0.1
	if c < 0.1 then
		for _, w in standIn do
			for _, cut in w.cuts do -- its side shows a little under its face
				cut.label.Position = UDim2.fromScale((cx + (LOGO_TEXT[1] + w.x) * z) / A, cy + (LOGO_TEXT[2] - LOGO_MY + w.y) * z + (if cut.layer == 2 then 0.055 * w.tall else 0))
			end
		end
	end
end

-- what the engine drew goes once the pictures lie under it
local function placeDrawn(now: number, H: number)
	if #drawn == 0 then
		return
	end
	local gone = if here.world then cl((now - here.world - 0.4) / 0.35) else 0 -- the pictures take 0.4 s
	for _, d in drawn do
		d.holder.Visible = not d.near or still < 0.5
		if gone >= 1 then
			d.holder:Destroy()
		elseif gone > 0 then
			for _, f in d.plates do
				f.BackgroundTransparency = gone
			end
		end
	end
	local light = if here.world then 1 - cl((now - here.world) / 0.4) else 1 -- light on light would be too much: it goes as they come
	for _, b in blobs do
		if light <= 0 then
			b.im:Destroy()
		else
			b.shade.Transparency, b.shade.BlurRadius = 1 - b.alpha * light, UDim.new(0, b.blur * b.im.Parent.AbsoluteSize.Y)
		end
	end
	if gone >= 1 then
		table.clear(drawn)
		table.clear(blobs)
	end
end

local function colourAt(p: number): Color3
	for i = 2, #RUN do
		local a, b = RUN[i - 1], RUN[i]
		if p <= (b[1] :: number) then
			return (a[2] :: Color3):Lerp(b[2] :: Color3, (p - (a[1] :: number)) / ((b[1] :: number) - (a[1] :: number)))
		end
	end
	return RUN[#RUN][2] :: Color3
end
local laid, filled = Vector2.zero, -1
local function placeBar(p: number, t: number, H: number, out: number)
	local bw = barWide()
	local s = BAR_H / bw -- the tube's height in its length
	if laid.X ~= A or laid.Y ~= H then -- what only the screen's shape changes
		laid = Vector2.new(A, H)
		bar.Size = UDim2.fromScale(bw / A, BAR_H)
		streak.Position, streak.Size = UDim2.fromScale(0.5, 0.2), UDim2.fromScale(1 - 0.39 * s, 0.14)
		rim.Size, rimLine.Thickness = UDim2.fromScale(1 - 0.036 * s, 0.964), math.max(1, 0.037 * BAR_H * H)
		tubeEdge.Thickness, markerEdge.Thickness = math.max(2, 0.0032 * H), math.max(2, 0.0032 * H)
		for i, l in lines do
			l.light.Position, l.light.Size = UDim2.fromScale(i / 5 + 0.0286 * s, 0.5), UDim2.fromScale(0.025 * s, 1)
			l.dark.Position, l.dark.Size = UDim2.fromScale(i / 5, 0.5), UDim2.fromScale(0.032 * s, 1)
		end
		marker.Size = UDim2.fromScale(0.27 * s, 0.84)
		percent.Position, percent.Size = UDim2.fromScale(0.5, 0.52), UDim2.fromScale(1.2 * s, 1.2)
		for _, w in standIn do
			for _, c in w.cuts do
				sizeCut(c, w.tall, H)
			end
		end
		for _, c in percentCuts or {} do
			sizeCut(c, 0.062, H)
			c.label.Position = UDim2.fromScale(0.5, 0.46 + (if c.layer == 2 then 0.05 else 0))
		end
		for _, c in wordCuts or {} do
			sizeCut(c, 0.086, H)
		end
		for _, c in markCuts or {} do
			sizeCut(c, 0.2, H)
		end
		local tall = math.max(28, 0.06 * H)
		skip.Size, skip.Position = UDim2.fromOffset(3 * tall, tall), UDim2.new(1, -2 * tall - 0.06 * H, 0, 0.035 * H + tall / 2) -- in the corner, clear of a phone's camera
		thumb.Visible, thumb.Size = tall < 46, UDim2.fromOffset(138, 46)
	end
	local y = (1 - back(cl((t - 0.05) / 0.5))) * 0.3 + 0.3 * io(out)
	bar.Position = UDim2.fromScale(0.5, BAR_Y + y)
	local x = 0.2 * s + (1 - 0.4 * s) * p -- the marker's middle
	marker.Position = UDim2.fromScale(x, 0.5)
	fill.Position, fill.Size = UDim2.fromScale(x / 2, 0.5), UDim2.fromScale(x, 1)
	if math.abs(x - filled) > 0.001 then
		filled = x
		local keys = {}
		for _, r in RUN do
			if (r[1] :: number) < x then
				table.insert(keys, ColorSequenceKeypoint.new((r[1] :: number) / x, r[2] :: Color3))
			end
		end
		local c = colourAt(x)
		table.insert(keys, ColorSequenceKeypoint.new(1, c))
		fillRun.Color = ColorSequence.new(keys)
		markerRun.Color = ColorSequence.new(c:Lerp(WHITE, 0.55), c:Lerp(Color3.new(), 0.06))
		beam.BackgroundColor3, beamRun.Offset = c:Lerp(WHITE, 0.4), Vector2.new(x - 0.5, 0)
	end
	writePercent(math.floor(p * 100 + 0.5))
end

---------------------------------------------------------------------------------------------------------- the tips
local theme: any = nil -- UI/UITheme, once the place is loaded
Random.new():Shuffle(TIPS) -- a new order every time, so it starts with another one and none comes twice in a row
local tipAt, tipFrom = 0, 0 -- which one stands there, and since when
local leaveAt: number? = nil -- when it began to leave
local asked = false -- a tap or a click: the next one
local rows: { any } = {}
local sculpted = false -- its words are in the game's own letters
root.InputBegan:Connect(function(input: InputObject)
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
		asked = true
	end
end)
-- the two rows of a tip: in a font every device has until the game's own letters are here
local function write(tip: { any })
	for _, r in rows do
		r.label:Destroy()
	end
	table.clear(rows)
	sculpted = theme ~= nil
	for i = 1, 2 do
		local r: any = {}
		if sculpted then
			r.label = theme.label(card, { Name = "Tip", Text = tip[3 + i], ZIndex = 37, Glow = true, XAlign = Enum.TextXAlignment.Left })
		else -- its glow, its side and its face, as the game's letters have them
			r.label = make("Frame", { Name = "Tip", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 37 }, card)
			r.glow = make("Frame", { Name = "Glow", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0, 0.54), ZIndex = 1 }, r.label)
			make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, r.glow)
			r.shade = make("UIShadow", { Color = Color3.fromRGB(150, 190, 255), Offset = UDim2.new() }, r.glow)
			r.cuts = {}
			for layer = 1, 3 do
				local l = make("TextLabel", { Name = "Words", BackgroundTransparency = 1, Position = UDim2.fromScale(0, if layer == 2 then 0.06 else 0), Size = UDim2.fromScale(1, 1), Font = Enum.Font.FredokaOne, Text = tip[3 + i], TextColor3 = if layer == 3 then WHITE else PALE[3], TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 1 + layer }, r.label)
				if layer == 3 then
					make("UIGradient", { Rotation = 90, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, PALE[1]), ColorSequenceKeypoint.new(0.45, PALE[1]), ColorSequenceKeypoint.new(1, PALE[2]) }) }, l)
				end
				r.cuts[layer] = { label = l, stroke = if layer < 3 then make("UIStroke", { Color = INK, LineJoinMode = Enum.LineJoinMode.Round }, l) else nil }
			end
		end
		rows[i] = r
	end
end
local function placeCard(t: number, now: number, H: number, out: number)
	if leaveAt and now - leaveAt > TIP_SLIDE or tipAt == 0 then -- the next one
		tipAt = tipAt % #TIPS + 1
		tipFrom, leaveAt, asked = now, nil, false
		write(TIPS[tipAt])
		picture.ImageRectOffset = Vector2.new(TIPS[tipAt][1] % 4 * 256, TIPS[tipAt][1] // 4 * 256)
		signs.Image = ids[TIPS[tipAt][3]]
	elseif not leaveAt and (asked or now - tipFrom > TIP_TIME) then
		leaveAt = now
	elseif theme and not sculpted then
		write(TIPS[tipAt])
	end
	local tip, was = TIPS[tipAt], TIPS[(tipAt - 2) % #TIPS + 1]
	local w = math.min(1.14, A * 0.7)
	local come, go = 1 - (1 - cl((now - tipFrom) / TIP_SLIDE)) ^ 3, if leaveAt then io(cl((now - leaveAt) / TIP_SLIDE)) else 0
	local seen = come * (1 - go)
	local x = if calm then 0 else 0.12 * (1 - come) - 0.12 * go -- it comes from the right and leaves to the left
	card.Position = UDim2.fromScale(0.5, CARD_Y + (1 - back(cl((t - 0.05) / 0.5))) * 0.4 + 0.5 * io(out))
	card.Size = UDim2.fromScale(w / A, CARD_H)
	sideEdge.Thickness, cardEdge.Thickness, cardRim.Thickness = 0.006 * H, 0.006 * H, math.max(1, 0.004 * H)
	local high, low = (was[2][1] :: Color3):Lerp(tip[2][1], come), (was[2][2] :: Color3):Lerp(tip[2][2], come)
	groundRun.Color, side.BackgroundColor3 = ColorSequence.new(high, low), low:Lerp(INK, 0.45)
	local tile = 0.085
	local run = if calm then 0 else t / 10 % 1
	signs.Size = UDim2.fromScale(1 + 2 * tile / w, 1 + 2 * tile / CARD_H)
	signs.TileSize = UDim2.fromScale(tile / (w + 2 * tile), tile / (CARD_H + 2 * tile))
	signs.Position = UDim2.fromScale(0.5 + run * tile / w, 0.5 - run * tile / CARD_H)
	signs.ImageTransparency = 1 - 0.26 * seen * arrived(tip[3], now)
	local function at(o: any, px: number, py: number, pw: number, ph: number) -- in screen heights from the card's middle
		o.Position, o.Size = UDim2.fromScale(0.5 + px / w, 0.5 + py / CARD_H), UDim2.fromScale(pw / w, ph / CARD_H)
	end
	local left, bob = -w / 2, if calm then 0 else math.sin(t * 1.9)
	at(word, left + 0.345, -0.098 + 0.003 * bob, 0.1 * TIP[2] / CELL, 0.1)
	for _, c in wordCuts or {} do
		c.label.Position = UDim2.fromScale(0.5 + (left + 0.345) / w, 0.5 + (-0.096 + 0.003 * bob + (if c.layer == 2 then 0.005 else 0)) / CARD_H)
	end
	for _, c in markCuts or {} do
		c.label.Position = UDim2.fromScale(0.5 + (left + 0.135) / w, 0.5 + (-0.012 - 0.006 * bob + (if c.layer == 2 then 0.012 else 0)) / CARD_H)
		c.label.Rotation = 8 + 3 * bob
	end
	at(picture, left + 0.135 + x, -0.012 - 0.006 * bob, 0.235, 0.235)
	picture.ImageTransparency, picture.Rotation = 1 - seen * arrived("tips", now), 3 * bob
	for i, r in rows do
		at(r.label, left + 0.27 + (w - 0.3) / 2 + x, if i == 1 then -0.018 else 0.051, w - 0.3, 0.073)
		if not r.cuts then
			r.label.TextTransparency = 1 - seen
			continue
		end
		for _, c in r.cuts do
			c.label.TextTransparency = 1 - seen
			if c.stroke then
				c.stroke.Thickness, c.stroke.Transparency = math.max(1.5, 0.0045 * H), 1 - seen
			end
		end
		r.glow.Size = UDim2.fromOffset(r.cuts[3].label.TextBounds.X, 0.036 * H)
		r.shade.BlurRadius, r.shade.Transparency = UDim.new(0, 0.036 * H), 1 - 0.6 * seen
	end
end

---------------------------------------------------------------------------------------------------------- progress
local skipped = false
local target, shown = 0.05, 0
local doneAt: number? = nil -- when the load reached 100% and the way out began
local broken: { [string]: boolean } = {} -- a moving piece that failed once stands still from then on
for _, b in { skip, thumb } do
	b.Activated:Connect(function()
		skipped = true
	end)
end
local function moving(name: string, fn: (...any) -> (), ...: any)
	if broken[name] then
		return
	end
	local ok, err = pcall(fn, ...)
	if not ok then
		broken[name] = true
		warn("[LoadingScreen] " .. name .. " stopped: " .. tostring(err))
	end
end

-- Studio QA seam: the workspace attribute QALoadingHold keeps the screen up that many seconds (for captures), at the progress
-- QALoadingAt while it is set (tools/loading_shot.py moves it, QALoadingTurn (the mascot's place on its orbit, in degrees) and
-- QALoadingRush (s into its leap) during the hold)
local held = STUDIO
local function qa(name: string): number?
	return if held then tonumber(workspace:GetAttribute(name)) else nil
end
local turn, pace = -0.5, 1 -- where it is on its orbit, and how fast it goes round
local beats = 0 -- how many times the wings have beaten
local rotS: CFrame? = nil -- the turn it shows: eased toward the way it faces
local leapFrom, leapWay = Vector3.new(0, 0, -1), Vector3.zero -- where it was at 100%, and how fast it flew
local function fly(now: number, H: number, F: number, dt: number)
	local rig = mascot
	if not flyAt or not rig then
		return
	end
	dt = math.min(dt, 0.05)
	local t = now - t0
	beats += dt * BEAT_HZ * (if F > 0 then 1.5 else 1)
	local ph = beats % 1
	local f = if ph < DOWN then math.cos(math.pi * ph / DOWN) else -math.cos(math.pi * (ph - DOWN) / (1 - DOWN)) -- +1 wings up, -1 down
	WING, FORE, HIND, KNEE = -8 + 30 * f, 30, -48, -26
	local pos, rot
	local aim = 0 -- 0 = its middle stands at pos, 1 = its head
	if F <= 0 then
		pace += ((if doneAt or target >= 1 then HURRY else 1) - pace) * (1 - math.exp(-dt * 4))
		turn = if calm then math.pi / 2 else math.rad(qa("QALoadingTurn") or math.deg(turn + dt * pace * (1 - 0.25 * math.sin(turn)) * 2 * math.pi / ROUND)) -- a little longer in front
		local far = 1 - io(cl((now - (flyAt :: number)) / 1.1)) -- it comes in from far off
		pos, rot = orbit(turn) + (if calm then Vector3.new(0, -0.05, -0.3) else Vector3.new(0, 0, -5 * far * far)), facing(turn)
		leapFrom, leapWay = pos, rot.LookVector * 0.55
	else
		-- it brakes and ducks, its hind legs under it and the wings up high; then it leaps: up a little, and into the lens
		local duck, s = io(cl(F / DUCK)), cl((F - DUCK) / (LEAP_T - DUCK))
		local from = leapFrom + leapWay * 0.22 * (1 - math.exp(-F / 0.22)) + Vector3.new(0, -0.06, -0.1) * duck
		local x, y, mid = A / 2 - from.X / from.Z, HY + from.Y / from.Z, io(cl(s / 0.75)) -- on the screen: to its middle, in an arc
		aim = mid
		pos = world(x + (A / 2 - x) * mid, y + (0.5 - y) * mid - 0.4 * s * (1 - s), -from.Z * (0.22 / -from.Z) ^ s ^ 1.5) -- it grows evenly
		local out = io(cl(s / 0.35))
		rot = CFrame.lookAt(Vector3.zero, -pos.Unit) * CFrame.Angles(math.rad(16 * duck * (1 - out)), 0, 0)
		WING = (-8 + 30 * f) * (1 - duck) + duck * (30 - 62 * io(cl(s / 0.4)) + 40 * io(cl((s - 0.45) / 0.5)))
		FORE, HIND, KNEE = 30 - 20 * duck + 62 * out, -48 + 84 * duck - 100 * out, -26 - 30 * duck + 44 * out
	end
	LAG[1] += (WING - LAG[1]) * (1 - math.exp(-dt * 15))
	LAG[2] += (LAG[1] - LAG[2]) * (1 - math.exp(-dt * 15))
	rotS = if rotS then rotS:Lerp(rot, 1 - math.exp(-dt * (if F > 0 then 11 else 9))) else rot
	rot = rotS :: CFrame
	local d = -pos.Z
	-- in front of the name it looks at the player, behind it where it flies
	local see = rot:VectorToObjectSpace(-pos.Unit)
	local look = if F > 0 then 1 else io(cl(0.5 + 1.6 * math.sin(turn)))
	HEAD = Vector3.new(cl(math.deg(math.asin(see.Y)), -20, 25), cl(math.deg(math.atan2(-see.X, -see.Z)), -62, 62), 0) * look
		+ Vector3.new(4 * math.sin(t * 1.7), if F > 0 then 30 * io(cl((F - 0.1) / 0.5)) else 0, 5 * math.sin(t * 1.1)) -- its eyes sit at the sides: turned a little, one looks at him in the leap
	local rootCF = CFrame.new(pos * STUDS) * rot
	rootCF += rootCF:VectorToWorldSpace(-centre - faceAt * aim) - Vector3.new(0, BOB * f, 0) -- each downstroke lifts it a little
	-- the dark edge: 0.09 studs wide, but never over EDGE_MAX pixels: the ink copies are shifted, not grown, so close up a
	-- wider shift splits them off as a second, black figure (owner, 2026-12-21)
	local e = math.clamp(0.09 * H / (d * STUDS), 1.5, math.max(1.5, EDGE_MAX * H / 1080))
	if slow or d < 0.42 then -- this near, the lens stands among the copies
		for _, copy in rig.edges do
			for _, p in copy do
				p:Destroy()
			end
		end
		table.clear(rig.edges)
	end
	pose(rig, rootCF, t, e / H * d * STUDS)
	local shut = t % 3.1 < 0.13
	for _, l in rig.lids do
		l.Transparency = if shut then 0 else 1
	end
	-- the frame round it: a square in steps of 32 pixels (at every new size the engine makes its picture anew), cut off at the
	-- screen; the camera looks through its middle, so on the page it is where it would be in a frame as big as the page
	local W, dist, r = A * H, pos.Magnitude, reach / STUDS
	local side = math.ceil((2 * r / math.sqrt(math.max(dist * dist - r * r, 1e-4)) * dist / d * H + 8) / 32) * 32
	local fw, fh = math.min(side, math.ceil(W)), math.min(side, math.ceil(H))
	local x0 = math.round(math.clamp(W / 2 + pos.X / d * H - fw / 2, 0, math.max(0, W - fw)))
	local y0 = math.round(math.clamp(H / 2 - pos.Y / d * H - fh / 2, 0, math.max(0, H - fh)))
	local fx, fy = (x0 + fw / 2 - W / 2) / H, (y0 + fh / 2 - H / 2) / H
	local fov = math.deg(2 * math.atan(fh / H / 2 / math.sqrt(1 + fx * fx + fy * fy)))
	cam.CFrame, cam.FieldOfView = CFrame.lookAt(Vector3.zero, Vector3.new(fx, -fy, -1)), fov
	view.Visible, view.LightDirection = F <= LEAP_T + 0.1, SUN:Lerp(FACE, cl(F / 0.5)).Unit
	view.Position, view.Size = UDim2.fromOffset(x0, y0), UDim2.fromOffset(fw, fh)
	view.ZIndex = if F > DUCK then FLY_TOP elseif F > 0 or math.sin(turn) > 0 then FLY_FRONT else FLY_Z
end

local late = 0 -- the share of the last frames that took over 1/25 s
local rushes = false -- the way out goes by its leap into the lens
local render = RunService.RenderStepped:Connect(function(dt: number)
	local goal = if (qa("QALoadingHold") or 0) > 0 then math.min(target, qa("QALoadingAt") or 1) else target
	shown += (goal - shown) * math.min(1, dt * 5)
	if goal >= 1 and shown > 0.995 then
		shown = 1
	end
	local now = os.clock()
	local t = now - t0
	local size = gui.AbsoluteSize
	A = math.max(size.X, 1) / math.max(size.Y, 1)
	calm = GuiService.ReducedMotionEnabled or theme ~= nil and theme.Motion.reduced == true
	late += ((if dt > 0.04 then 1 else 0) - late) * 0.03
	slow = slow or t > 3 and late > 0.6
	still = cl(still + (if calm or slow then dt else -dt) / 0.5)
	for _, p in pics do
		p.im.ImageTransparency = 1 - p.alpha * arrived(p.name, now) * (if p.near then 1 - still else 1)
	end
	local F = qa("QALoadingRush") or if doneAt and rushes then now - (doneAt :: number) else -1
	moving("world", placeWorld, t, now, size.Y)
	moving("logo", placeLogo, t, now)
	moving("nests", placeNests, t, F)
	moving("drawn", placeDrawn, now, size.Y)
	local function done(cuts: { Cut }?, name: string): { Cut }? -- the picture's own words are there
		if not cuts or not here[name] or now - here[name] < 0.3 then
			return cuts
		end
		for _, c in cuts do
			c.label:Destroy()
		end
		return nil
	end
	percentCuts, wordCuts, markCuts = done(percentCuts, "digits"), done(wordCuts, "digits"), done(markCuts, "tips")
	moving("bar", placeBar, shown, t, size.Y, cl(F / 0.8))
	moving("tips", placeCard, t, now, size.Y, cl(F / 0.8))
	moving("flight", fly, now, size.Y, F, dt)
	if not skip.Visible and t > SKIP_AFTER and not doneAt then
		skip.Visible = true
	elseif doneAt then
		skip.Visible = false
	end
end)

-- waits for cond (polled at 10 Hz) up to limit seconds, never past HARD_TIMEOUT, and not at all once SKIP was pressed
local function waitUntil(cond: () -> boolean, limit: number): boolean
	local stop = math.min(os.clock() + limit, t0 + HARD_TIMEOUT)
	while not cond() and not skipped and os.clock() < stop do
		task.wait(0.1)
	end
	return cond()
end

waitUntil(function(): boolean
	return game:IsLoaded()
end, HARD_TIMEOUT)
task.spawn(function()
	safely("letters", function()
		theme = (require :: any)(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
	end)
end)
target = 0.3
waitUntil(function(): boolean
	local c = player.Character
	return c ~= nil and c:FindFirstChild("HumanoidRootPart") ~= nil
end, HARD_TIMEOUT)
target = 0.45
waitUntil(function(): boolean
	return player:GetAttribute("DataLoaded") == true
end, HARD_TIMEOUT)
target = 0.6
waitUntil(function(): boolean
	return player:GetAttribute("ClientModules") ~= nil -- ClientBootstrap: every controller has run Init
end, HARD_TIMEOUT)
target = 0.7

-- the hub's assets: the HubIsland model (what has streamed in) and the pictures of the first screen, by the first word of
-- their name. The windows, cards and films fetch their own paintings: with them it was 57 MB for every player (2026-12-22)
local FIRST: { [string]: boolean } = { cover = true, icon = true, letter = true, ui = true, vfx = true, gloss = true, stud = true, stripes = true }
local list: { any } = {}
local hub = workspace:FindFirstChild("HubIsland")
if hub then
	table.insert(list, hub)
end
local shared = ReplicatedStorage:FindFirstChild("Shared")
local uiFolder = shared and shared:FindFirstChild("UI")
local idsModule = uiFolder and uiFolder:FindFirstChild("UIAssetIds")
if idsModule and idsModule:IsA("ModuleScript") then
	local ok, ids = pcall(require :: any, idsModule)
	if ok and type(ids) == "table" then
		for name, v in ids do
			if type(v) == "string" and FIRST[string.match(name, "^%a+") or ""] and string.find(v, "rbxassetid://", 1, true) then
				local im = Instance.new("ImageLabel") -- asked with a label: an id alone answers Failure
				im.Image = v
				table.insert(list, im)
			end
		end
	end
end
local total, loaded, preloaded = math.max(1, #list), 0, false
task.spawn(function()
	pcall(function()
		ContentProvider:PreloadAsync(list, function()
			loaded += 1
		end)
	end)
	preloaded = true
end)
waitUntil(function(): boolean
	target = 0.7 + 0.28 * math.min(1, loaded / total) -- the model counts each of its assets, so this only ever caps at 1
	return preloaded
end, PRELOAD_MAX)

target = 1
local from = os.clock()
while not skipped and os.clock() - from < (qa("QALoadingHold") or 0) do
	task.wait(0.1)
end
held = false
local newcomer = player:GetAttribute("IntroPending") == true -- before LoadingReady: the opening film answers that by clearing it
player:SetAttribute("LoadingReady", true)
-- the way out: the bar reaches 100%, the mascot leaps into the lens, and as it fills it the clouds rush in from the sides and
-- shut over the screen (owner, 2026-12-23: "I really liked that look of the clouds"). After SKIP, in Reduced Motion or without
-- the mascot they shut at once
if not skipped then
	waitUntil(function(): boolean
		return shown >= 1
	end, 3)
	local stop = os.clock() + 2.5
	while flyAt and not calm and not skipped and math.sin(turn) < 0.5 and os.clock() < stop do
		task.wait() -- it leaps from in front of the name
	end
end
local clouds: any = nil
if player:GetAttribute("ClientModules") ~= nil then -- it is loaded, so the require cannot wait
	safely("clouds", function()
		clouds = (require :: any)(player:FindFirstChild("PlayerScripts"):FindFirstChild("UI"):FindFirstChild("CloudCover"))
	end)
end
rushes = not skipped and not calm and flyAt ~= nil
doneAt = os.clock()
if rushes then
	task.wait(LEAP_T - MEET) -- they meet as its face fills the lens; sooner, and they hid it while it was small
end
if clouds then
	safely("clouds", function()
		clouds.Look() -- it has a screen from here on: over this one while it shuts, and then back in its own place
		local own = playerGui:FindFirstChild("CloudCover") :: ScreenGui
		local order = own.DisplayOrder
		own.DisplayOrder = gui.DisplayOrder + 1
		clouds.Close(SHUT)
		own.DisplayOrder = order
	end)
else
	TweenService:Create(cover, TweenInfo.new(SHUT), { BackgroundTransparency = 0 }):Play()
	task.wait(SHUT)
end
render:Disconnect()
if clouds then -- the wall of clouds lives there for as long as the game needs; clicks pass through it from here on
	root:Destroy()
end
-- a new player: hold until the opening film runs (Cine/OpeningFilm, it starts once Root is gone) or, without it, until the intro
-- flight is in the air (the server clears IntroPending as it starts it), so the first thing they see is the sky, not the pad
local introStop = os.clock() + (if skipped then 1 else INTRO_HOLD)
while (player:GetAttribute("IntroPending") == true or clouds and newcomer and player:GetAttribute("FilmName") == nil) and player:GetAttribute("ActiveState") == "Hub" and os.clock() < introStop do
	task.wait()
end
if player:GetAttribute("ActiveState") ~= "Hub" then
	task.wait(0.25) -- the first flight frames move the character and the camera into the sky under the cover
end
if clouds then
	clouds.Open()
else -- the sheet of sky has held until now
	root:Destroy()
	TweenService:Create(cover, TweenInfo.new(0.3), { BackgroundTransparency = 1 }):Play()
	task.wait(0.3)
end
gui:Destroy()
