local Guide = _G.SoloAdventureGuide

-- 3.3.5 SetCreature supplies each model's native camera, position, and scale.
-- Keep this table for encounters that must use a static fallback, plus rare
-- explicit exceptions with overrideNative=true. Ordinary bosses must not
-- overwrite the client-calculated framing.
Guide.AdventureGuideBossFramingIndex = {
    [11502] = { -- Ragnaros: particle-heavy model is unstable in 3.3.5
        disabled = true,
    },
    [22520] = { -- Karazhan chess event (composite encounter)
        disabled = true,
    },
    [23426] = { -- Illidari Council (composite encounter)
        disabled = true,
    },
}
