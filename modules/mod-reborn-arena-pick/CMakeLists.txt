# mod-reborn-arena-pick (ARENAPICK1A): per-player arena map preference + match filter
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/mod_reborn_arena_pick_loader.cpp")
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/ArenaPick.cpp")

AC_ADD_SCRIPT_LOADER("mod_reborn_arena_pick" "${CMAKE_CURRENT_LIST_DIR}/src/loader.h")
AC_ADD_CONFIG_FILE("${CMAKE_CURRENT_LIST_DIR}/conf/mod_reborn_arena_pick.conf.dist")
