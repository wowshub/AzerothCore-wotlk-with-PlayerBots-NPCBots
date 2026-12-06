local SMQ = _G.SoloMainQuest

local TargetQuestBadge = {}
SMQ.RegisterModule("TargetQuestBadge", TargetQuestBadge)

local TARGET_BADGE_SIZE = 28
local badgeFrame
local badgeTexture

local function isShown(frame)
    return frame and frame.IsShown and frame:IsShown()
end

local function markerTexture(marker)
    if not marker then
        return nil
    end
    return marker.texture
        or SMQ.TaskTypes:GetTexture(marker.typeKey, string.lower(marker.state or "AVAILABLE"))
end

local function ensureBadge()
    if badgeFrame or not TargetFrame or not UIParent then
        return
    end

    badgeFrame = CreateFrame("Frame", "SoloMainQuestTargetBadgeFrame", UIParent)
    badgeFrame:SetFrameStrata("TOOLTIP")
    badgeFrame:SetFrameLevel(1000)
    badgeFrame:SetWidth(TARGET_BADGE_SIZE)
    badgeFrame:SetHeight(TARGET_BADGE_SIZE)
    badgeFrame:SetPoint("TOPRIGHT", TargetFrame, "TOPRIGHT", -35, -8)

    badgeTexture = badgeFrame:CreateTexture("SoloMainQuestTargetBadge", "OVERLAY")
    badgeTexture:SetDrawLayer("OVERLAY", 7)
    badgeTexture:SetAllPoints(badgeFrame)
    badgeFrame:Hide()
end

function TargetQuestBadge:Update()
    ensureBadge()
    if not badgeFrame or not badgeTexture then
        return
    end
    if not isShown(TargetFrame) or (UnitExists and not UnitExists("target")) then
        badgeFrame:Hide()
        return
    end

    local marker = SMQ.MarkerResolver:ResolveUnit("target")
    local texture = markerTexture(marker)
    if not texture then
        badgeFrame:Hide()
        return
    end

    badgeTexture:SetTexture(texture)
    badgeFrame:Show()
end

function TargetQuestBadge:Initialize()
    self:Update()
end

for _, eventName in ipairs({
    "PLAYER_TARGET_CHANGED",
    "QUEST_LOG_UPDATE",
    "STATUS_UPDATED",
    "DIALOG_QUEST_STATES_UPDATED",
    "PLAYER_ENTERING_WORLD",
}) do
    SMQ.RegisterListener(eventName, function()
        TargetQuestBadge:Update()
    end)
end
