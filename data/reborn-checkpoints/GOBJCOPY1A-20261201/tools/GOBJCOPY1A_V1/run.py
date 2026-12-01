# -*- coding: utf-8 -*-
"""Load the patched addon in Lua 5.1 with stand-in frames, then press Copy with and without a selection."""
import io, sys
from lupa.lua51 import LuaRuntime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
code = open(r'D:\_zsdc\gobj\out\GObjectEditorUI\GObjectEditorUI.lua', encoding='utf-8').read()
lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute(r'''
sent, buttons, frames, events = {}, {}, {}, nil
local function widget(kind, name, parent)
  local w = {kind = kind, scripts = {}, shown = true, enabled = true, text = "", checked = false}
  local mt = {}
  mt.__index = function(t, k)
    if k == "SetScript" then return function(self, n, f) self.scripts[n] = f end end
    if k == "GetScript" then return function(self, n) return self.scripts[n] end end
    if k == "HookScript" then return function() end end
    if k == "SetText" then return function(self, v) self.text = v end end
    if k == "GetText" then return function(self) return self.text end end
    if k == "Enable" then return function(self) self.enabled = true end end
    if k == "Disable" then return function(self) self.enabled = false end end
    if k == "SetChecked" then return function(self, v) self.checked = v end end
    if k == "GetChecked" then return function(self) return self.checked end end
    if k == "Show" then return function(self) self.shown = true end end
    if k == "Hide" then return function(self) self.shown = false end end
    if k == "IsShown" then return function(self) return self.shown end end
    if k == "CreateTexture" or k == "CreateFontString" then return function() return widget("child") end end
    if k == "GetFontString" or k == "GetNormalTexture" or k == "GetHighlightTexture" or k == "GetPushedTexture" then return function() return widget("child") end end
    if k == "GetFrameLevel" or k == "GetValue" or k == "GetWidth" or k == "GetHeight" or k == "GetEffectiveScale" then return function() return 1 end end
    if type(k) == "string" and k:match("^[A-Z]") then return function() end end
    return nil
  end
  setmetatable(w, mt)
  if kind == "Button" then buttons[#buttons + 1] = w end
  if name then _G[name] = w end
  frames[#frames + 1] = w
  return w
end
function CreateFrame(kind, name, parent, template) local w = widget(kind, name, parent) if template == "FauxScrollFrameTemplate" then w.kind = "Scroll" end return w end
UIParent = widget("Frame"); GameTooltip = widget("Frame"); Minimap = widget("Frame"); DEFAULT_CHAT_FRAME = widget("Frame")
GameFontNormal, GameFontHighlightSmall, GameFontNormalSmall, GameFontDisableSmall = {}, {}, {}, {}
function SendAddonMessage(prefix, payload) sent[#sent + 1] = payload end
function RegisterAddonMessagePrefix() end
function UnitName() return "Tester" end
function PlaySoundFile() end function PlaySound() end
function FauxScrollFrame_GetOffset() return 0 end function FauxScrollFrame_Update() end function FauxScrollFrame_OnVerticalScroll() end function FauxScrollFrame_SetOffset() end
function UIDropDownMenu_SetWidth() end function UIDropDownMenu_Initialize() end function UIDropDownMenu_CreateInfo() return {} end function UIDropDownMenu_AddButton() end
SlashCmdList = {}
function hooksecurefunc() end
function GetCursorPosition() return 0, 0 end
function tinsert(t, v) table.insert(t, v) end
UISpecialFrames = {}
strsplit = function(sep, text) local out = {} for part in string.gmatch(text .. sep, "(.-)" .. sep) do out[#out + 1] = part end return unpack(out) end
''')
lua.execute(code)
lua.execute(r'''
local copies = {}
for _, b in ipairs(buttons) do if b.text == "Copy 复制" then copies[#copies + 1] = b end end
assert(#copies == 2, "two copy buttons, found " .. #copies)
-- find the addon's own event handler to feed it server answers
local handler
for _, f in ipairs(frames) do if f.scripts.OnEvent then handler = f.scripts.OnEvent end end
assert(handler, "no event handler")
local n = #sent
copies[1].scripts.OnClick(copies[1])
assert(#sent == n, "nothing is sent without a selection")
copiesList = copies
_G.handler = handler
''')
print('addon loaded, two buttons present, no message without a selection')
src = code
import re
ops = re.findall(r'opcode == "(SELECTED|HELLO[^"]*|ACCESS[^"]*)"', src)
print('server answers the addon understands (sample):', sorted(set(ops))[:5])
verified = re.search(r'local ACCESS_VERIFIED = "([^"]+)"', src).group(1)
# a selection answer as the module formats it
mod = open(r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\modules\mod-gobject-editor\src\GObjectEditor.cpp', encoding='utf-8', errors='replace').read()
fmt = mod[mod.index('BuildSelectedPayload('):][:900]
print(fmt[:600])
lua.globals().VERIFIED = verified
lua.execute(r'''
local function server(text) handler(frames[1], "CHAT_MSG_ADDON", "GE", text, "WHISPER", "Tester") end
server(VERIFIED)
server("SELECTED:16201837:616907:12991:2222.7100:1727.2600:739.9910:3.6428:0.0000:Windstone")
assert(copiesList[1].enabled and copiesList[2].enabled, "enabled with a selection")
local n = #sent
copiesList[1].scripts.OnClick(copiesList[1])
assert(sent[#sent] == "PLACE_TEMPLATE:616907" and #sent == n + 1, "sent " .. tostring(sent[#sent]))
server("SELECTED:16300001:616907:12991:2224.0000:1728.0000:739.9000:1.0000:0.0000:Windstone")
server("PLACE_OK:16300001:616907:Windstone")
copiesList[2].scripts.OnClick(copiesList[2])
assert(sent[#sent] == "PLACE_TEMPLATE:616907" and #sent == n + 2, "second copy")
print("COPY BUTTONS OK: select, copy, copy the new one again")
''')
