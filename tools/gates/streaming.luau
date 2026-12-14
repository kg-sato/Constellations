-- reads the place's streaming settings (Day 10: the wake-up sets stand far from the hub)
local out = {}
for _, p in { "StreamingEnabled", "StreamingIntegrityMode", "StreamingMinRadius", "StreamingTargetRadius", "StreamOutBehavior", "ModelStreamingBehavior", "FallenPartsDestroyHeight" } do
	local ok, v = pcall(function() return (workspace :: any)[p] end)
	table.insert(out, p .. "=" .. tostring(if ok then v else "?"))
end
return table.concat(out, " ")
