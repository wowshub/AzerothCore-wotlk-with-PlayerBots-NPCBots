# mod-reborn-effects (EFX2A): chosen death / world-spawn / hearthstone visual effects
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/mod_reborn_effects_loader.cpp")
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/RebornEffects.cpp")

AC_ADD_SCRIPT_LOADER("mod_reborn_effects" "${CMAKE_CURRENT_LIST_DIR}/src/loader.h")
