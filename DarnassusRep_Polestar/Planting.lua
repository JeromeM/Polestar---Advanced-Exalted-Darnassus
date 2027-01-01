-- Generated file. License: GPL-3.0-only.
-- Growing Morrowgrain: the Evergreen Pouch works once every 10 minutes. While one of the two quests still needs some and the player carries what a planting
-- takes, says when the pouch is ready (Polestar's banner, its sound, a chat line), then again every 10 minutes until it is used.
local READY = {
enUS="Ready: plant again",
frFR="Prête : replantez",
deDE="Bereit: neu pflanzen",
esES="Lista: vuelve a plantar",
ptBR="Pronta: plante de novo",
ruRU="Готово: сажайте снова",
trTR="Hazır: yeniden ek",
koKR="준비됨: 다시 심으세요",
zhCN="已就绪：可以再次种植",
zhTW="已就緒：可以再次種植",
esMX="Lista: vuelve a plantar",
}
local ns = Polestar
local C = ns and ns.Compat
if not (C and C.GetItemCooldown and C.GetItemCount and C.IsOnQuest and C_Timer and C_Timer.NewTicker) then return end
local QUESTS, EACH = { 3785, 3791 }, 10 -- each asks for 10 Morrowgrain
local POUCH, SEEDS, SOIL, GRAIN = 11020, 11022, 11018, 11040
local EVERY, FIRST, AGAIN = 5, 30, 600 -- seconds: between two looks, before the first reminder, before the next one
local due
local function lacking()
	local want = 0
	for _, q in ipairs(QUESTS) do
		if C.IsOnQuest(q) then want = want + EACH end
	end
	if want == 0 then return nil end
	local have = C.GetItemCount(GRAIN) or 0
	if have >= want or (C.GetItemCount(POUCH) or 0) < 1 or (C.GetItemCount(SEEDS) or 0) < 1 or (C.GetItemCount(SOIL) or 0) < 2 then return nil end
	return have, want
end
local function name(id) return ns.Names and ns.Names.Item and ns.Names.Item(id) or "" end
local function tell(have, want)
	local lang = ns.Names and ns.Names.Language and ns.Names.Language()
	local title, line = name(POUCH), (READY[lang] or READY.enUS) .. " \194\183 " .. name(GRAIN) .. " " .. have .. "/" .. want
	local alerts = ns.Nav and ns.Nav.alerts
	if alerts and alerts.ShowNotice then alerts.ShowNotice(title, line, 12) end
	if ns.PlaySound then ns.PlaySound((SOUNDKIT and SOUNDKIT.IG_QUEST_LIST_COMPLETE) or 878, "SFX") end
	if ns.Print then ns.Print(title .. ": " .. line) end
end
local function look()
	local have, want = lacking()
	if not have then due = nil return end
	local now = GetTime()
	local start, duration = C.GetItemCooldown(POUCH)
	local left = duration > 1.5 and start + duration - now or 0 -- 1.5: the global cooldown
	if left > 0 then due = now + left return end
	due = due or now + FIRST
	if now < due or C.InCombat() then return end
	due = now + AGAIN
	tell(have, want)
end
C_Timer.NewTicker(EVERY, function() pcall(look) end)
