local Guide = _G.SoloAdventureGuide

local BossModel = {}
Guide.AdventureGuideDetailBossModel = BossModel

local DEFAULT_SCALE = 1
local DEFAULT_ROTATION = 0.61 -- FrameXML Model_OnLoad default
local MINIMUM_ZOOM_FACTOR = 0.35
local MAXIMUM_ZOOM_FACTOR = 2.50
local ZOOM_FACTOR_STEP = 0.10
local ROTATION_PER_PIXEL = 0.012
local TWO_PI = math.pi * 2
local MESH_LOAD_TIMEOUT_SECONDS = 3
local FRAMING_STABILITY_SECONDS = 0.35
local FRAMING_SAMPLE_EPSILON = 0.0001
local MESH_RETRY_DELAYS = {0.10, 0.30}
local DEFAULT_PROFILE = {}

local requestMachine = Guide.AdventureGuideModelRequest:Create(
    Guide.Protocol, function() return GetTime and GetTime() or 0 end)
local activeController

function BossModel:GetDiagnosticDisplayState(controller)
    controller = controller or activeController
    if not controller or activeController ~= controller
        or controller.mode ~= "overview" or controller.boss == nil then
        return "hidden"
    end
    if not self:CanDisplayBoss(controller.boss) then
        return "fallback_disabled"
    end
    if controller.modelReady and requestMachine.status == "ready" then
        return "model_ready"
    end
    if controller.stabilizingUntil then
        return "framing_stabilizing"
    end
    if controller.meshPending then
        return "mesh_pending"
    end
    if requestMachine.status == "waiting" then
        return "request_waiting"
    elseif requestMachine.status == "retry_wait" then
        return "request_retry"
    elseif requestMachine.status == "apply" then
        return "request_apply"
    elseif requestMachine.status == "fallback" then
        return "fallback_error"
    end
    return "fallback_error"
end

function BossModel:GetDiagnosticSnapshot(controller)
    controller = controller or activeController
    local boss = controller and controller.boss or nil
    local state = controller and controller.state or nil
    local basePositionArgs = state and state.basePositionArgs or nil
    local portrait
    if boss and Guide.AdventureGuideDetailBossList
        and type(Guide.AdventureGuideDetailBossList.ResolvePortrait) == "function" then
        portrait = Guide.AdventureGuideDetailBossList:ResolvePortrait(boss)
    end
    local function isShown(widget)
        if not widget or type(widget.IsShown) ~= "function" then
            return nil
        end
        local ok, shown = pcall(widget.IsShown, widget)
        return ok and shown == true or false
    end
    return {
        active = controller ~= nil and activeController == controller,
        bossEntry = boss and boss.creditEntry or nil,
        requestStatus = requestMachine.status,
        requestEntry = requestMachine.entry,
        requestId = requestMachine.requestId,
        requestGeneration = requestMachine.generation,
        requestReason = requestMachine.reason,
        displayState = self:GetDiagnosticDisplayState(controller),
        modelReady = controller and controller.modelReady or false,
        meshPending = controller and controller.meshPending or false,
        meshRetryIndex = controller and controller.meshRetryIndex or nil,
        pendingModelPath = controller and controller.pendingModelPath or nil,
        stabilizingModelPath = controller
            and controller.stabilizingModelPath or nil,
        stabilizingUntil = controller and controller.stabilizingUntil or nil,
        meshEntry = controller and controller.meshEntry or nil,
        meshGeneration = controller and controller.meshGeneration or nil,
        loadStartedAt = controller and controller.loadStartedAt or nil,
        fallbackTexture = portrait,
        fallbackIsDefault = portrait ~= nil
            and portrait == Guide.AdventureGuideAssets.bossDefault,
        baseScale = state and state.baseScale or nil,
        basePositionArg1 = basePositionArgs and basePositionArgs[1] or nil,
        basePositionArg2 = basePositionArgs and basePositionArgs[2] or nil,
        basePositionArg3 = basePositionArgs and basePositionArgs[3] or nil,
        zoomFactor = state and state.zoomFactor or nil,
        appliedScale = state and state.baseScale and state.zoomFactor
            and state.baseScale * state.zoomFactor or nil,
        appliedPositionArg1 = basePositionArgs and basePositionArgs[1] or nil,
        appliedPositionArg2 = basePositionArgs and basePositionArgs[2] or nil,
        appliedPositionArg3 = basePositionArgs and basePositionArgs[3] or nil,
        camera = state and state.camera or nil,
        rotation = state and state.rotation or nil,
        loadedModelPath = controller
            and self:GetLoadedModelPath(controller.model) or nil,
        modelVisible = controller and isShown(controller.model) or false,
        fallbackVisible = controller and isShown(controller.fallback) or false,
    }
end

function BossModel:GetFrameType()
    return "DressUpModel"
end

function BossModel:GetMinimumZoomFactor()
    return MINIMUM_ZOOM_FACTOR
end

function BossModel:GetMaximumZoomFactor()
    return MAXIMUM_ZOOM_FACTOR
end

function BossModel:GetFramingProfile(entry)
    local index = Guide.AdventureGuideBossFramingIndex or {}
    return index[entry] or DEFAULT_PROFILE
end

function BossModel:CanDisplayBoss(boss)
    local valid = boss ~= nil
        and boss.creditType == 0
        and type(boss.creditEntry) == "number"
        and boss.creditEntry > 0
        and boss.creditEntry == math.floor(boss.creditEntry)
    if not valid then
        return false
    end
    return self:GetFramingProfile(boss.creditEntry).disabled ~= true
end

function BossModel:RotationAfterDrag(rotation, deltaX)
    local result = (rotation or DEFAULT_ROTATION)
        + (deltaX or 0) * ROTATION_PER_PIXEL
    result = result % TWO_PI
    if result < 0 then
        result = result + TWO_PI
    end
    return result
end


function BossModel:ZoomFactorAfterWheel(factor, delta)
    local result = (factor or 1) + (delta or 0) * ZOOM_FACTOR_STEP
    if result < MINIMUM_ZOOM_FACTOR then
        return MINIMUM_ZOOM_FACTOR
    elseif result > MAXIMUM_ZOOM_FACTOR then
        return MAXIMUM_ZOOM_FACTOR
    end
    return result
end

function BossModel:ShouldShowModel(mode, boss)
    return mode == "overview" and self:CanDisplayBoss(boss)
end

function BossModel:CreateInteractionState()
    return {
        dragging = false,
        cursorX = nil,
        rotation = DEFAULT_ROTATION,
        camera = nil,
        zoomFactor = nil,
        nativeScale = nil,
        nativePositionArgs = nil,
        baseScale = nil,
        basePositionArgs = nil,
    }
end

function BossModel:BeginDrag(state, cursorX)
    state.dragging = true
    state.cursorX = cursorX
end

function BossModel:EndDrag(state)
    state.dragging = false
    state.cursorX = nil
end

function BossModel:UpdateDrag(state, cursorX, model, isMouseButtonDown)
    if not state.dragging then
        return false
    end
    if type(isMouseButtonDown) == "function"
        and not isMouseButtonDown("LeftButton") then
        self:EndDrag(state)
        return false
    end
    local deltaX = cursorX - state.cursorX
    local nextRotation = self:RotationAfterDrag(state.rotation, deltaX)
    if model and type(model.SetRotation) == "function" then
        local ok = pcall(model.SetRotation, model, nextRotation)
        if not ok then
            self:EndDrag(state)
            return false
        end
    end
    state.cursorX = cursorX
    state.rotation = nextRotation
    return true
end

function BossModel:FinishDrag(state, cursorX, model)
    local updated = self:UpdateDrag(state, cursorX, model)
    self:EndDrag(state)
    return updated
end

function BossModel:ApplyCreature(model, entry)
    if not model or type(entry) ~= "number" or entry <= 0
        or type(model.SetCreature) ~= "function" then
        return false
    end
    if type(model.ClearModel) == "function" then
        pcall(model.ClearModel, model)
    end
    local ok = pcall(model.SetCreature, model, entry)
    return ok
end

function BossModel:GetLoadedModelPath(model)
    if not model or type(model.GetModel) ~= "function" then
        return nil
    end
    local ok, modelPath = pcall(model.GetModel, model)
    if ok and type(modelPath) == "string" and modelPath ~= "" then
        return modelPath
    end
    return nil
end

function BossModel:HasLoadedModel(model)
    return self:GetLoadedModelPath(model) ~= nil
end

function BossModel:ApplyResolvedVisibility(model, fallback, loaded)
    if loaded then
        model:Show()
        fallback:Hide()
    else
        model:Hide()
        fallback:Show()
    end
end

function BossModel:CaptureNativeFraming(model, state)
    if not model or not state then
        return false
    end
    if type(model.GetModelScale) ~= "function"
        or type(model.GetPosition) ~= "function" then
        return false
    end

    local scaleOk, scale = pcall(model.GetModelScale, model)
    local positionOk, horizontal, vertical, depth = pcall(
        model.GetPosition, model)
    if not scaleOk or type(scale) ~= "number" or scale <= 0
        or not positionOk or type(horizontal) ~= "number"
        or type(vertical) ~= "number" or type(depth) ~= "number" then
        return false
    end

    state.nativeScale = scale
    state.nativePositionArgs = {horizontal, vertical, depth}
    return true
end

function BossModel:NativeFramingMatches(scale, positionArgs, state)
    if type(scale) ~= "number" or type(positionArgs) ~= "table"
        or not state or type(state.nativeScale) ~= "number"
        or type(state.nativePositionArgs) ~= "table" then
        return false
    end
    if math.abs(scale - state.nativeScale) > FRAMING_SAMPLE_EPSILON then
        return false
    end
    for index = 1, 3 do
        if type(positionArgs[index]) ~= "number"
            or type(state.nativePositionArgs[index]) ~= "number"
            or math.abs(positionArgs[index] - state.nativePositionArgs[index])
                > FRAMING_SAMPLE_EPSILON then
            return false
        end
    end
    return true
end

function BossModel:ApplyFraming(model, state, profile)
    if not model or not state then
        return false
    end
    profile = profile or DEFAULT_PROFILE
    local overrideNative = profile.overrideNative == true
    local scale = state.nativeScale or DEFAULT_SCALE
    local nativePositionArgs = state.nativePositionArgs or {0, 0, 0}
    local arg1 = nativePositionArgs[1] or 0
    local arg2 = nativePositionArgs[2] or 0
    local arg3 = nativePositionArgs[3] or 0

    if overrideNative then
        if type(profile.scale) == "number" and profile.scale > 0 then
            scale = profile.scale
        end
        local positionArgs = profile.positionArgs or nativePositionArgs
        arg1 = type(profile.horizontal) == "number"
            and profile.horizontal
            or (type(positionArgs[1]) == "number" and positionArgs[1] or 0)
        arg2 = type(profile.vertical) == "number"
            and profile.vertical
            or (type(positionArgs[2]) == "number" and positionArgs[2] or 0)
        arg3 = type(profile.depth) == "number"
            and profile.depth
            or (type(positionArgs[3]) == "number" and positionArgs[3] or 0)
    end
    -- 3.3.5 predefined cameras can lock the creature-facing controls.
    -- Preserve SetCreature's default rotatable camera unless a profile was
    -- explicitly calibrated with a camera index.
    local camera = type(profile.camera) == "number" and profile.camera or nil
    local rotation = type(profile.rotation) == "number"
        and self:RotationAfterDrag(profile.rotation, 0) or DEFAULT_ROTATION

    local cameraOk = true
    if camera ~= nil and type(model.SetCamera) == "function" then
        cameraOk = pcall(model.SetCamera, model, camera)
    end
    local scaleOk = true
    local positionOk = true
    if overrideNative then
        scaleOk = type(model.SetModelScale) == "function"
            and pcall(model.SetModelScale, model, scale)
        positionOk = type(model.SetPosition) == "function"
            and pcall(model.SetPosition, model, arg1, arg2, arg3)
    end
    local rotationOk = type(model.SetRotation) == "function"
        and pcall(model.SetRotation, model, rotation)
    if cameraOk ~= true or scaleOk ~= true or positionOk ~= true
        or rotationOk ~= true then
        return false
    end

    state.baseScale = scale
    state.basePositionArgs = {arg1, arg2, arg3}
    state.zoomFactor = 1
    state.rotation = rotation
    state.camera = camera
    return true
end

function BossModel:ApplyZoomFactor(model, state, zoomFactor)
    if not model or not state or type(state.baseScale) ~= "number"
        or type(zoomFactor or state.zoomFactor) ~= "number"
        or type(model.SetModelScale) ~= "function" then
        return false
    end
    local nextZoomFactor = zoomFactor or state.zoomFactor
    local ok = pcall(model.SetModelScale, model,
        state.baseScale * nextZoomFactor)
    if ok then
        state.zoomFactor = nextZoomFactor
    end
    return ok
end

local function requestNeedsUpdate()
    return requestMachine.status == "waiting"
        or requestMachine.status == "retry_wait"
        or requestMachine.status == "apply"
end

function BossModel:RefreshUpdateScript(host, interactionState, handler,
        meshPending, stabilizingUntil)
    if not host then
        return
    end
    if meshPending or stabilizingUntil
        or (interactionState and interactionState.dragging)
        or requestNeedsUpdate() then
        host:SetScript("OnUpdate", handler)
    else
        host:SetScript("OnUpdate", nil)
    end
end

local function getCursorX()
    local x = GetCursorPosition()
    local scale = UIParent and UIParent:GetEffectiveScale() or 1
    return x / scale
end

local function isCurrentMeshLifecycle(controller)
    local bossEntry = controller.boss and controller.boss.creditEntry
    return activeController == controller
        and type(controller.meshEntry) == "number"
        and bossEntry == controller.meshEntry
        and requestMachine.entry == controller.meshEntry
        and requestMachine.generation == controller.meshGeneration
end

local function handleActiveUpdate()
    local controller = activeController
    if not controller then
        return
    end

    local now = GetTime and GetTime() or 0
    if controller.meshPending and not isCurrentMeshLifecycle(controller) then
        controller.modelReady = false
        controller.meshPending = false
        controller.meshRetryIndex = nil
        controller.pendingModelPath = nil
        controller.stabilizingModelPath = nil
        controller.stabilizingUntil = nil
        controller.loadStartedAt = nil
        controller.meshEntry = nil
        controller.meshGeneration = nil
        controller:ApplyVisibility()
    end
    if (controller.meshPending or controller.stabilizingUntil)
        and controller.loadStartedAt
        and now - controller.loadStartedAt >= MESH_LOAD_TIMEOUT_SECONDS then
        controller.modelReady = false
        controller.meshPending = false
        controller.meshRetryIndex = nil
        controller.pendingModelPath = nil
        controller.stabilizingModelPath = nil
        controller.stabilizingUntil = nil
        controller.loadStartedAt = nil
        controller.meshEntry = nil
        controller.meshGeneration = nil
        requestMachine.status = "fallback"
        requestMachine.reason = "MODEL_LOAD_TIMEOUT"
        requestMachine:InvalidateWarm(
            controller.boss and controller.boss.creditEntry)
        controller:ApplyVisibility()
    end
    if controller.meshPending then
        local modelPath = BossModel:GetLoadedModelPath(controller.model)
        if modelPath and controller.pendingModelPath == modelPath then
            local captured = BossModel:CaptureNativeFraming(
                controller.model, controller.state)
            local profile = BossModel:GetFramingProfile(
                controller.boss and controller.boss.creditEntry)
            local framed = captured and BossModel:ApplyFraming(
                controller.model, controller.state, profile) or false
            if framed then
                controller.meshPending = false
                controller.meshRetryIndex = nil
                controller.pendingModelPath = nil
                controller.stabilizingModelPath = modelPath
                controller.stabilizingUntil = now
                    + FRAMING_STABILITY_SECONDS
            else
                -- Native framing can be unavailable for a rendered frame while
                -- 3.3.5 finishes loading the creature. Keep the static portrait
                -- and retry until the existing bounded load deadline expires.
                controller.meshPending = true
                controller.pendingModelPath = modelPath
            end
            controller:ApplyVisibility()
        elseif modelPath then
            -- A non-empty path is only accepted after it remains identical
            -- on a second rendered frame.
            controller.pendingModelPath = modelPath
        else
            controller.pendingModelPath = nil
        end

        local retryDelay = MESH_RETRY_DELAYS[
            controller.meshRetryIndex or 1]
        if controller.meshPending and not modelPath and retryDelay
            and now - (controller.loadStartedAt or now) >= retryDelay then
            BossModel:ApplyCreature(controller.model,
                controller.boss and controller.boss.creditEntry)
            controller.meshRetryIndex = (controller.meshRetryIndex or 1) + 1
        end

    end

    if controller.stabilizingUntil then
        local modelPath = BossModel:GetLoadedModelPath(controller.model)
        if not isCurrentMeshLifecycle(controller) then
            controller.modelReady = false
            controller.meshPending = false
            controller.meshRetryIndex = nil
            controller.pendingModelPath = nil
            controller.stabilizingModelPath = nil
            controller.stabilizingUntil = nil
            controller.loadStartedAt = nil
            controller.meshEntry = nil
            controller.meshGeneration = nil
            controller:ApplyVisibility()
        elseif modelPath ~= controller.stabilizingModelPath then
            -- DressUpModel can briefly keep the previous creature's path after
            -- SetCreature. Any path replacement must be confirmed again from
            -- scratch before it is allowed to replace the static portrait.
            controller.modelReady = false
            controller.meshPending = true
            controller.meshRetryIndex = 1
            controller.pendingModelPath = modelPath
            controller.stabilizingModelPath = nil
            controller.stabilizingUntil = nil
            -- Keep the original load deadline. A client that oscillates
            -- between nil/old/new paths must still reach the bounded timeout.
            controller:ApplyVisibility()
        else
            if now >= controller.stabilizingUntil then
                local sample = {}
                local captured = BossModel:CaptureNativeFraming(
                    controller.model, sample)
                if captured then
                    local stable = BossModel:NativeFramingMatches(
                        sample.nativeScale, sample.nativePositionArgs,
                        controller.state)
                    controller.state.nativeScale = sample.nativeScale
                    controller.state.nativePositionArgs = {
                        sample.nativePositionArgs[1],
                        sample.nativePositionArgs[2],
                        sample.nativePositionArgs[3],
                    }
                    local profile = BossModel:GetFramingProfile(
                        controller.boss and controller.boss.creditEntry)
                    local framed = BossModel:ApplyFraming(
                        controller.model, controller.state, profile)
                    if stable and framed then
                        controller.modelReady = true
                        controller.stabilizingModelPath = nil
                        controller.stabilizingUntil = nil
                        controller.loadStartedAt = nil
                        requestMachine:MarkLoaded(controller.meshEntry)
                        controller.meshEntry = nil
                        controller.meshGeneration = nil
                    end
                else
                    -- Break the consecutive-sample chain, but do not fail the
                    -- request for one transient getter result.
                    controller.state.nativeScale = nil
                    controller.state.nativePositionArgs = nil
                end
                controller:ApplyVisibility()
            else
                controller.modelReady = false
                controller:ApplyVisibility()
            end
        end
    end

    local action, entry = requestMachine:Update(
        now)
    if action == "apply" then
        local currentLifecycle = activeController == controller
            and controller.boss ~= nil
            and controller.boss.creditEntry == entry
            and requestMachine.entry == entry
        local applied = currentLifecycle
            and BossModel:ApplyCreature(controller.model, entry)
        controller.modelReady = false
        if applied then
            controller.meshEntry = entry
            controller.meshGeneration = requestMachine.generation
            controller.meshPending = true
            controller.meshRetryIndex = 1
            controller.pendingModelPath = nil
            controller.stabilizingModelPath = nil
            controller.stabilizingUntil = nil
            controller.loadStartedAt = now
        else
            controller.meshEntry = nil
            controller.meshGeneration = nil
            controller.meshPending = false
            controller.meshRetryIndex = nil
            controller.pendingModelPath = nil
            controller.stabilizingModelPath = nil
            controller.stabilizingUntil = nil
            controller.loadStartedAt = nil
            requestMachine.status = "fallback"
            requestMachine.reason = "APPLY_FAILED"
            requestMachine:InvalidateWarm(entry)
        end
        controller:ApplyVisibility()
    elseif action == "fallback" then
        controller.modelReady = false
        controller.meshPending = false
        controller.meshRetryIndex = nil
        controller.pendingModelPath = nil
        controller.stabilizingModelPath = nil
        controller.stabilizingUntil = nil
        controller.loadStartedAt = nil
        controller.meshEntry = nil
        controller.meshGeneration = nil
        requestMachine:InvalidateWarm(entry or requestMachine.entry)
        controller:ApplyVisibility()
    end

    if controller.state.dragging then
        BossModel:UpdateDrag(controller.state, getCursorX(),
            controller.model, IsMouseButtonDown)
    end
    controller:RefreshOnUpdate()
end

function BossModel:HandleModelAck(requestId, entry, status, reason)
    local handled = requestMachine:HandleAck(
        requestId, entry, status, reason)
    if handled and activeController then
        activeController.modelReady = false
        activeController.meshPending = false
        activeController.meshRetryIndex = nil
        activeController.pendingModelPath = nil
        activeController.stabilizingModelPath = nil
        activeController.stabilizingUntil = nil
        activeController.loadStartedAt = nil
        activeController.meshEntry = nil
        activeController.meshGeneration = nil
        activeController:ApplyVisibility()
        activeController:RefreshOnUpdate()
    end
    return handled
end

if Guide.RegisterListener then
    Guide.RegisterListener("ADVENTURE_GUIDE_MODEL_ACK",
        function(requestId, entry, status, reason)
            BossModel:HandleModelAck(requestId, entry, status, reason)
        end)
end

function BossModel:Build(parent, viewportMetrics)
    viewportMetrics = viewportMetrics or {}
    local viewportWidth = type(viewportMetrics.width) == "number"
        and viewportMetrics.width or 318
    local viewportHeight = type(viewportMetrics.height) == "number"
        and viewportMetrics.height or 250
    local viewportX = type(viewportMetrics.x) == "number"
        and viewportMetrics.x or 0
    local viewportY = type(viewportMetrics.y) == "number"
        and viewportMetrics.y or -68
    local controller = {
        boss = nil,
        mode = "overview",
        state = self:CreateInteractionState(),
        modelReady = false,
        meshPending = false,
        meshRetryIndex = nil,
        pendingModelPath = nil,
        stabilizingModelPath = nil,
        stabilizingUntil = nil,
        meshEntry = nil,
        meshGeneration = nil,
        loadStartedAt = nil,
    }

    controller.frame = CreateFrame("Frame", nil, parent)
    controller.frame:SetWidth(viewportWidth)
    controller.frame:SetHeight(viewportHeight)
    controller.frame:SetPoint("TOP", parent, "TOP",
        viewportX, viewportY)

    controller.backdrop = controller.frame:CreateTexture(nil, "BACKGROUND")
    controller.backdrop:SetAllPoints(controller.frame)
    controller.backdrop:SetTexture(0.035, 0.025, 0.045, 1)

    controller.model = CreateFrame(
        BossModel:GetFrameType(), nil, controller.frame)
    controller.model:SetAllPoints(controller.frame)
    controller.model:SetAlpha(0)
    controller.model:Hide()

    controller.fallbackLayer = CreateFrame("Frame", nil, controller.frame)
    controller.fallbackLayer:SetAllPoints(controller.frame)
    if type(controller.fallbackLayer.SetFrameLevel) == "function" then
        local modelLevel = type(controller.model.GetFrameLevel) == "function"
            and controller.model:GetFrameLevel() or 0
        controller.fallbackLayer:SetFrameLevel(modelLevel + 5)
    end
    controller.fallback = controller.fallbackLayer:CreateTexture(nil, "ARTWORK")
    controller.fallback:SetAllPoints(controller.fallbackLayer)
    controller.fallback:SetTexture(Guide.AdventureGuideAssets.bossDefault)

    controller.input = CreateFrame("Frame", nil, controller.frame)
    controller.input:SetAllPoints(controller.frame)
    if type(controller.input.SetFrameLevel) == "function" then
        local frameLevel = type(controller.frame.GetFrameLevel) == "function"
            and controller.frame:GetFrameLevel() or 0
        local modelLevel = type(controller.model.GetFrameLevel) == "function"
            and controller.model:GetFrameLevel() or frameLevel
        local fallbackLevel = type(controller.fallbackLayer.GetFrameLevel) == "function"
            and controller.fallbackLayer:GetFrameLevel() or modelLevel
        controller.input:SetFrameLevel(
            math.max(frameLevel, modelLevel, fallbackLevel) + 5)
    end

    function controller:Acquire()
        if activeController ~= self then
            if activeController then
                BossModel:EndDrag(activeController.state)
                requestMachine:Release()
                activeController.modelReady = false
                activeController.meshPending = false
                activeController.meshRetryIndex = nil
                activeController.pendingModelPath = nil
                activeController.stabilizingModelPath = nil
                activeController.stabilizingUntil = nil
                activeController.loadStartedAt = nil
                activeController.meshEntry = nil
                activeController.meshGeneration = nil
                activeController.frame:SetScript("OnUpdate", nil)
                activeController.model:SetAlpha(0)
                activeController.model:Hide()
                activeController.input:EnableMouse(false)
                activeController.input:EnableMouseWheel(false)
                activeController.fallback:Show()
                activeController.frame:Hide()
            end
            activeController = self
        end
        return self
    end

    function controller:ApplyVisibility()
        local showBoss = self.mode == "overview" and self.boss ~= nil
        if not showBoss then
            self.frame:Hide()
            if activeController == self then
                self.model:SetAlpha(0)
                self.model:Hide()
                self.input:EnableMouse(false)
                self.input:EnableMouseWheel(false)
            end
            return
        end
        self.frame:Show()
        local canRender = activeController == self
            and BossModel:CanDisplayBoss(self.boss)
            and (requestMachine.status == "apply"
                or requestMachine.status == "ready")
        if canRender then
            self.model:Show()
        else
            self.model:SetAlpha(0)
            self.model:Hide()
        end
        local ready = canRender and self.modelReady
            and requestMachine.status == "ready"
        self.model:SetAlpha(ready and 1 or 0)
        self.input:EnableMouse(ready)
        self.input:EnableMouseWheel(ready)
        if ready then
            self.fallback:Hide()
        else
            self.fallback:Show()
        end
    end

    function controller:RefreshOnUpdate()
        if activeController == self then
            BossModel:RefreshUpdateScript(
                self.frame, self.state, handleActiveUpdate,
                self.meshPending, self.stabilizingUntil)
        end
    end

    function controller:SetBoss(boss)
        self:Acquire()
        self.boss = boss
        BossModel:EndDrag(self.state)
        self.state = BossModel:CreateInteractionState()
        self.modelReady = false
        self.meshPending = false
        self.meshRetryIndex = nil
        self.pendingModelPath = nil
        self.stabilizingModelPath = nil
        self.stabilizingUntil = nil
        self.loadStartedAt = nil
        self.meshEntry = nil
        self.meshGeneration = nil
        if self.model.ClearModel then
            pcall(self.model.ClearModel, self.model)
        end
        self.fallback:SetTexture(
            Guide.AdventureGuideDetailBossList:ResolvePortrait(boss))
        if self.mode == "overview" and BossModel:CanDisplayBoss(boss) then
            requestMachine:SelectBoss(boss)
        else
            requestMachine:SelectBoss(nil)
        end
        self:ApplyVisibility()
        self:RefreshOnUpdate()
    end

    function controller:SetMode(mode)
        local leavingOverview = self.mode == "overview" and mode ~= "overview"
        local enteringOverview = self.mode ~= "overview" and mode == "overview"
        if leavingOverview and activeController == self then
            requestMachine:Release()
            self.modelReady = false
            self.meshPending = false
            self.meshRetryIndex = nil
            self.pendingModelPath = nil
            self.stabilizingModelPath = nil
            self.stabilizingUntil = nil
            self.loadStartedAt = nil
            self.meshEntry = nil
            self.meshGeneration = nil
            if self.model.ClearModel then
                pcall(self.model.ClearModel, self.model)
            end
        end
        self.mode = mode
        if enteringOverview and activeController == self
            and BossModel:CanDisplayBoss(self.boss) then
            requestMachine:SelectBoss(self.boss)
        end
        self:ApplyVisibility()
        self:RefreshOnUpdate()
    end

    function controller:Release()
        self.boss = nil
        self.modelReady = false
        self.meshPending = false
        self.meshRetryIndex = nil
        self.pendingModelPath = nil
        self.stabilizingModelPath = nil
        self.stabilizingUntil = nil
        self.loadStartedAt = nil
        self.meshEntry = nil
        self.meshGeneration = nil
        BossModel:EndDrag(self.state)
        self.frame:Hide()
        self.model:SetAlpha(0)
        self.fallback:Show()
        self.input:EnableMouse(false)
        self.input:EnableMouseWheel(false)
        if activeController ~= self then
            return
        end
        requestMachine:Release()
        if self.model.ClearModel then
            pcall(self.model.ClearModel, self.model)
        end
        self.model:Hide()
        self.frame:SetScript("OnUpdate", nil)
        activeController = nil
    end

    controller.input:EnableMouse(false)
    controller.input:EnableMouseWheel(false)
    controller.input:SetScript("OnMouseDown", function(_, button)
        if activeController == controller and button == "LeftButton"
            and controller.modelReady then
            BossModel:BeginDrag(controller.state, getCursorX())
            controller:RefreshOnUpdate()
        end
    end)
    controller.input:SetScript("OnMouseUp", function()
        if activeController == controller then
            BossModel:FinishDrag(
                controller.state, getCursorX(), controller.model)
            controller:RefreshOnUpdate()
        end
    end)
    controller.frame:SetScript("OnHide", function()
        if activeController == controller then
            BossModel:EndDrag(controller.state)
            controller:RefreshOnUpdate()
        end
    end)
    controller.input:SetScript("OnMouseWheel", function(_, delta)
        if activeController == controller and controller.modelReady then
            local nextZoomFactor = BossModel:ZoomFactorAfterWheel(
                controller.state.zoomFactor, delta)
            BossModel:ApplyZoomFactor(
                controller.model, controller.state, nextZoomFactor)
            controller:RefreshOnUpdate()
        end
    end)

    controller.frame:Hide()
    return controller
end
