local Guide = _G.SoloAdventureGuide

local RewardDisplay = {}
Guide.AdventureGuideRewardDisplay = RewardDisplay

local function addRow(rows, kind, label, value)
    if value == nil or value == "" then
        return
    end
    rows[#rows + 1] = {
        kind = kind,
        text = label .. tostring(value),
        value = value,
    }
end

function RewardDisplay:BuildModel(reward, hasClaimProvider)
    reward = reward or {}
    local rows = {}
    for _, item in ipairs(reward.items or {}) do
        addRow(rows, "item", "物品：", item)
    end
    addRow(rows, "experience", "经验：", reward.experience)
    addRow(rows, "money", "金币：", reward.money)
    addRow(rows, "currency", "货币：", reward.currency)
    addRow(rows, "certificate", "证明：", reward.certificate)
    addRow(rows, "unlock", "解锁：", reward.unlock)
    addRow(rows, "title", "称号：", reward.title)
    return {
        rows = rows,
        showClaimButton = hasClaimProvider == true and reward.claimable == true,
    }
end
