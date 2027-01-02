# Updates after the release (plan, 2 January 2027)
The owner: "we could introduce new 4 sections and a new feature at section 16". Two updates, each on a Saturday at 10:00 Toronto (15:00 UTC), when most children play. Each one is announced as an event on the game's page and brings a code. Names and details are proposals until he has said yes.

## Update 1, Saturday 9 January: "Beyond the Sun"
**New feature at section 16: the Star Map.** Whoever lands in First Light gets it, with one short film.
- Stars float in the flights from then on, in every section: farther away, more stars. They are on the way, nobody has to search.
- At home stands the Star Map, one window with one big button, like every upgrade: the stars he has fill the next picture in the sky (Pegasus, Phoenix, Dragon ...).
- A finished picture stands in the sky over his pen for everybody to see, and makes all his flights better for ever: more luck, more pen money, more training, in turn.
- No money comes out of it, nothing is lost, no starting over. 12 pictures, each needs about one and a half times the stars of the one before, so that the last ones last for weeks.
- Why this one: it gives the last section a reason to go on, makes old sections worth flying again, is seen by others, and is one button.

**Section 17, Asgard Gates:** golden halls on a rainbow bridge, thunder in the distance. Boss: the wolf Fenrir.
**Section 18, Phoenix Nest:** black rock, rivers of fire, giant feathers of light. Boss: the Elder Phoenix.
Each with its wings, its training wind, 8 pets with real block bodies, its picture, its badge. Code: `ASGARD`.

## Update 2, Saturday 16 January: "The Jade Dragon"
**Section 19, Jade Heavens:** floating green palaces, lanterns, long clouds. Boss: the Jade Dragon.
**Section 20, Throne of Titans:** the top of the sky, giants of stone and stars. Boss: the Titan; the rarest pet of the game.
Two new wings, 16 pets, a 13th to 16th picture for the Star Map. Code: `JADE`.

## Numbers
- Time in a section goes on climbing by 0.6 minutes: about 11.0, 11.6, 12.2 and 12.8 minutes in 17 to 20. Prices are fitted with `tools/pace_fit.py`.
- New rarities are not needed: the ladder moves up by one rung a section as before.

## After that
- Frostfall runs 21 days from the release, so a new season's event is due in its last week (Lunar New Year 2027 is on 6 February: it suits the Jade Heavens).
- What comes next is decided by the statistics: where players leave (`docs/CONTRACTS.md`, section 7), not by this page.

## What has to change in the code for 20 sections
`ZonesConfig`, `WingsConfig`, `PetsConfig`, `WorkshopConfig.Winds`, `Ladders.Luck`, the corridor's builders, the map bar (20 gates), the Index, `EventsConfig` and the gates that count to 16. First step of update 1: find every 16 that means "the last section" and read it from `ZonesConfig`.
