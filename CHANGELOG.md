# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [1.6.7] - 2027-01-02

Restart the game completely after updating: this version adds a file. Some step
numbers changed, and Polestar carries your progress over.

### Changed
- New guide titles: number, zones and the base reputation the guide gives, for
  example "Darnassus 05/20 · Feralas, Ashenvale · +2538 rep". The chapter is no
  longer repeated, since the guide menu already shows it.
- Morrowgrain Research and The Mystery of Morrowgrain no longer make you wait in
  Darnassus. You plant along the way while following the guide, and hand in the
  Morrowgrain on a later visit, or at the end of guide 06 if it is ready.

### Added
- A reminder when the Evergreen Pouch is ready again, every 10 minutes, with a
  banner, a sound and a chat line. It stops once you have enough Morrowgrain, or
  when you run out of seeds or soil.
- How to grow Morrowgrain: what each planting takes, how many to expect, and
  where to get Un'Goro Soil (gathered on the route, or at the auction house).

### Fixed
- The Mystery of Morrowgrain no longer sends you to Redridge Mountains.
- Timed quests can now be finished in time. Five of them were picked up long
  before their hand-in: The Newest Member of the Family, Supplies for
  Nethergarde, A Meal Served Cold, MacKreel's Moonshine and Iverron's Antidote.
  You now take each one right before its trip, and the step shows its time limit.
- Escort quests start as soon as you accept them, but eight of them had other
  tasks in between, such as The Sleeper Has Awakened and Mist. You now take each
  one right before the escort.
- Polestar no longer accepts timed quests ahead of their step.
- 21 quests were put off for no reason, and are now done as soon as they can be.
  For example, the follow-up of Calm Before the Storm (+200 reputation) is
  offered in the temple and handed in close by, but the guide came back for it
  ten guides later. The route is slightly shorter.
- A flight step is now skipped when you have nothing left to do where it lands.
  For example, guide 05 sent you to Feathermoon even if only Thalanaar was left,
  then asked you to take a second flight. The arrow now leads to one direct
  flight. Every flight step was checked.

## [1.6.6] - 2027-01-01

A full check of the pack against Questie and Polestar's data. Progress in the
Quests chapter is kept.

### Changed
- Shorter step titles: a step that asks you to kill or collect something now
  shows only the quest name. Polestar already shows the zone and the target
  below it.
- 13 quests moved from the main route to the Dungeons chapter, because their
  objective is inside a dungeon or depends on one (Alcaz Prison, Blackmaw Hold,
  The Drowned City and others). The Dungeons chapter has a new route, in 6
  guides instead of 5.
- Kill objectives inside a dungeon now name the dungeon, and 4 more quests warn
  about elite enemies.

### Fixed
- Five quests were asked for before they were available: The Goddess Provides,
  Trek to Ashenvale, Holy Diver, Old Habits and The Work of Grimand Elmore.
- 54 objectives had a wrong height, which made Polestar give up on the path: no
  dotted trail, straight lines on the minimap, or a flight dropped after a few
  seconds.
- Escort quests are now described as escorts.
- Steps whose title was only a zone name now show the quest.

## [1.6.5] - 2026-12-31

First public release.

### Added
- 29 guides covering 934 Alliance quests: 800 that give Darnassus reputation and
  134 that unlock them, with an arrow, quantities, drop sources, vendors and
  reputation for each quest.
- Four chapters: Quests, Dungeons, PvP and Repeatables.
- An optimized route across Kalimdor and the Eastern Kingdoms, with a flight
  suggested wherever it clearly beats the road.
- Texts in English, French, German, Spanish (Spain and Latin America), Brazilian
  Portuguese, Russian, Turkish, Korean, Simplified and Traditional Chinese, all
  in a single addon folder.
