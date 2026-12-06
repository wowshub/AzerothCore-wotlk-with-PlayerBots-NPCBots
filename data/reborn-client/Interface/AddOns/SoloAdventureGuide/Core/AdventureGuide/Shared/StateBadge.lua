local Guide = _G.SoloAdventureGuide

local StateBadge = {}
Guide.AdventureGuideStateBadge = StateBadge

local STYLES = {
    locked = {label = "未解锁", color = {0.52, 0.52, 0.52}},
    available = {label = "可以开始", color = {0.96, 0.76, 0.18}},
    active = {label = "进行中", color = {1.00, 0.82, 0.20}},
    claimable = {label = "待领取", color = {1.00, 0.62, 0.10}},
    completed = {label = "已完成", color = {0.42, 0.84, 0.42}},
    unopened = {label = "筹备中", color = {0.42, 0.42, 0.42}},
    syncing = {label = "同步中", color = {0.64, 0.72, 0.82}},
    unknown = {label = "暂无记录", color = {0.58, 0.58, 0.58}},
}

function StateBadge:GetStyle(state)
    return STYLES[state] or STYLES.unknown
end

function StateBadge:Create(parent)
    local label = parent:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
    function label:SetState(state)
        local style = StateBadge:GetStyle(state)
        self.state = state
        self:SetText(style.label)
        if self.SetTextColor then
            self:SetTextColor(style.color[1], style.color[2], style.color[3])
        end
    end
    return label
end
