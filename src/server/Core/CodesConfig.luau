--!strict
-- CodesConfig (owner, 2027-01-02: "a small code box in settings, have the codes in the description"): the codes of the game, typed into the box on
-- top of the Settings (HubAction "UseCode", HubServer). It stays on the server: what a game sends to its players can be read, a code for later too.
--   Code    capital letters and digits only; the player may type small ones
--   Gifts   what HubServer's openGifts can give, never a pet and nothing by chance: Potion / Train / Money for Minutes, Snow = Count Snowflakes
--   Ends    Unix time, UTC seconds, after which it is over; without it, it stays open
--   Frost   only while Frostfall runs (EventsConfig.FrostState): Snowflakes buy nothing after it
-- Each once a save (the save's Codes). To rest all of them or one: docs/CONTRACTS.md, "The off-switch" (UseCode, CodeRELEASE).
return {
	{ Code = "RELEASE", Gifts = { { Kind = "Potion", Minutes = 10 }, { Kind = "Train", Minutes = 10 } } }, -- as much as the hourly chest
	{ Code = "FROSTFALL", Gifts = { { Kind = "Snow", Count = 50 } }, Frost = true }, -- as much as two visits' free gifts
} :: { { Code: string, Gifts: { any }, Ends: number?, Frost: boolean? } }
