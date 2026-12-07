--!strict
-- UIAssetIds (coordinator-owned, generated): uploaded UI image ids by name, from assets/ui/manifest.json via tools/img_upload.py.
-- UI code must fall back to procedural styling when a name is missing or the image has not loaded yet (moderation delay).
local UIAssetIds: { [string]: string } = {}

return UIAssetIds
