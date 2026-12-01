# -*- coding: utf-8 -*-
"""GOBJCOPY1A: add a one click "copy the selected object" button to the GObject editor addon (client only)."""
import io, os, sys, shutil, hashlib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
J = os.path.join
SRC = u'C:\\000ref\\WarcraftXL试装_client\\Interface\\AddOns\\GObjectEditorUI'
W = r'D:\_zsdc\gobj'
OUT = J(W, 'out', 'GObjectEditorUI')
os.makedirs(OUT, exist_ok=True)
raw = open(J(SRC, 'GObjectEditorUI.lua'), 'rb').read()
nl = b'\r\n' if raw.count(b'\r\n') > raw.count(b'\n') // 2 else b'\n'
s = raw.decode('utf-8').replace('\r\n', '\n')
assert 'CopySelectedObject' not in s


def sub(old, new):
    global s
    assert s.count(old) == 1, (old, s.count(old))
    s = s.replace(old, new)


# 1. the action: place one more of the selected entry in front of the character, with the module's own placing command
sub('''local function UndoSelectedPosition()''', '''local function CopySelectedObject()
    local obj = state.selectedObject
    local entry = obj and tonumber(obj.entry)
    if not state.selectedGuid or not entry or entry <= 0 then
        SetText(frame.status, "Status: select an object first, then Copy")
        return
    end

    if state.selectedKind == "NPC" then
        SetText(frame.status, "Status: copying NPC entry " .. tostring(entry) .. "...")
        SendGE("PLACE_CREATURE_TEMPLATE:" .. tostring(entry))
    else
        SetText(frame.status, "Status: copying GameObject entry " .. tostring(entry) .. "...")
        SendGE("PLACE_TEMPLATE:" .. tostring(entry))
    end
end

local function UndoSelectedPosition()''')
# 2. the buttons: in the full window and in the small controls window
sub('''end, "Restore the selected [GOBJ] or [NPC] to its saved position from this session.")
frame.restoreButton:SetPoint("TOPLEFT", frame.leftPanel, "TOPLEFT", 15, -310)
''', '''end, "Restore the selected [GOBJ] or [NPC] to its saved position from this session.")
frame.restoreButton:SetPoint("TOPLEFT", frame.leftPanel, "TOPLEFT", 15, -310)

local COPY_TOOLTIP = "复制：在你面前 2 码放一个和当前选中项相同的 [GOBJ]/[NPC]，立即写入数据库并选中新的那个。\\nCopy: place another one of the selected entry in front of you."
frame.copyButton = MakeButton(frame.leftPanel, "Copy 复制", 115, 30, function()
    CopySelectedObject()
end, COPY_TOOLTIP)
frame.copyButton:SetPoint("TOPLEFT", frame.leftPanel, "TOPLEFT", 15, -450)
''')
sub('''frame.controlsOnlyMovementLabel:SetPoint("TOPLEFT", frame.controlsOnlyFrame, "TOPLEFT", 10, -58)
''', '''frame.controlsOnlyMovementLabel:SetPoint("TOPLEFT", frame.controlsOnlyFrame, "TOPLEFT", 10, -58)

frame.controlsOnlyCopyButton = MakeButton(frame.controlsOnlyFrame, "Copy 复制", 148, 20, function()
    CopySelectedObject()
end, "复制一个相同的到你面前 / Copy the selected entry in front of you")
frame.controlsOnlyCopyButton:SetPoint("TOPLEFT", frame.controlsOnlyFrame, "TOPLEFT", 322, -55)
''')
# 3. greyed out until something is selected
sub('''    local canDelete = state.access and (hasSelection or state.lastPlacedCreatureGuid ~= nil)
''', '''    for _, copy in ipairs({ frame.copyButton, frame.controlsOnlyCopyButton }) do
        if state.access and hasSelection then
            copy:Enable()
        else
            copy:Disable()
        end
    end

    local canDelete = state.access and (hasSelection or state.lastPlacedCreatureGuid ~= nil)
''')
sub('MakeLabel(frame.rightPanel, "Version: 0.3.2", "GameFontDisableSmall")', 'MakeLabel(frame.rightPanel, "Version: 0.3.4", "GameFontDisableSmall")')
out = s.replace('\n', nl.decode()).encode('utf-8')
open(J(OUT, 'GObjectEditorUI.lua'), 'wb').write(out)
toc = open(J(SRC, 'GObjectEditorUI.toc'), 'rb').read()
assert toc.count(b'Version: 0.3.3') == 1
open(J(OUT, 'GObjectEditorUI.toc'), 'wb').write(toc.replace(b'Version: 0.3.3', b'Version: 0.3.4'))
print('patched', len(raw), '->', len(out), 'newline', nl)
