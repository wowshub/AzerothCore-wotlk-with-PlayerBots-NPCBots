---
name: repair-wow64-ground-decals-vulkan
description: 修复 64 位客户端(Vulkan 后端)脚下选中圈、地面技能落点圈、圆影等地面投影贴图不显示；也用于任何依赖固定管线自动贴图坐标(texgen)的效果"画了但看不见"。
---

# 64 位客户端地面光圈不显示(Vulkan 无 texgen)

来源：DECALVK1A V1，2026-12-16。用户实测原话：“光圈出来了，敌对和友方都有，暴风雪的圈也有了”。

## 症状
- 选中目标脚下没有圈(敌对、友方都没有)；暴风雪等地面技能没有落点圈；无报错、无 Lua 错误。
- CVar `ObjectSelectionCircle`、`projectedTextures` 都是 1。
- 全身黄色描边是另一个功能(`unitOutline*`，`UnitOutlineGather.cpp`)，和本问题无关。

## 根因
- 带 `WOWDECOMP_RETAIL_ASSETS` 编译时，`GxDefaultApi()` 返回 Vulkan(Config.wtf 里没有 gxApi 也一样)。
- `CGxDeviceVulkan::ITexTransforms` 和固定管线着色器 `Ff.vert` 不做 texgen。
- `ProjectTexRender2d`(`WoW/Source/WorldClient/shadow.cpp`)靠 `GxRs_TexGen0/1 = EyeLinear` 生成贴图坐标，所以三角面提交了却取不到贴图。

## 修法
只改 `shadow.cpp`：`DeviceApi() == GxApi_Vulkan` 时
- 用 `GxVBF_PCT2`(位置、颜色、两组 UV，32 字节)，CPU 计算 `uv = 位置 * (批次矩阵*视图平移) * 贴图矩阵`，两组分别用 texMatrix、fadeMatrix；
- `TexGen0/1`、`TextureShader0/1` 置 0，顶点/像素着色器置空；颜色走 `GxFormatColor`；
- 三角形取舍与 `ProjectTexBuildVertexBufferVariant` 一致(heightList、`flags & 0x4`、背面过滤)；
- D3D9 路径保持原样。
补丁全文：仓库 `data/reborn-checkpoints/DECALVK1A/shadow_vulkan_decal.patch`；原包 `000Ascendupdate20261216/claudefix_20261216_阶段DECALVK1A_V1_地面光圈修复_Claude`。

## 排查顺序(下次同类问题)
1. 问清是哪个 exe；用哈希找到与它完全一致的源码树，再动手(本次：`D:\_zsdc\aq2\src` 的产物 = 现场 b8e7cf46)。
2. 先确认后端：`Engine/Source/Gx/Gx.cpp` 的 `GxDefaultApi()`。不要默认以为是 D3D9——本次先读了 D3D9 后端，走了弯路。
3. 在该后端里查要用到的固定管线功能是否实现(texgen、纹理矩阵、雾、alpha test)。
4. 贴图是否被补丁覆盖：StormLib 逐补丁扫；ctypes 必须给 `SFileOpenArchive/SFileOpenFileEx/SFileReadFile` 设 `restype = c_bool`，否则失败会读成成功，出现大量“0 字节文件”假象。
5. 32 位 `Wow.exe` 不能拿来做对照：读 SkillLine 时内存不足崩溃。

## 边界(未覆盖，不得写成已验收)
- 装饰模型(doodad)表面的那部分投影在 Vulkan 下跳过。
- `ProjectTex2dDrawShaderEffect`(`World::ProjectTextureCallback`)未改、未查调用场景。
- 斜坡/台阶/室内、圆影外观、性能未单独回报。
- D3D11/OpenGL 后端、手机版未处理未验证。
- CoA 任务怪脚下黄圈是另一个功能，未做。

## 上游参考
ilusixn/azerothcore-wotlk-coa issue #54(2026-11-20，同一症状：贴花提交了但不显示)。本修法是按本项目代码自行实现，没有使用上游代码。
