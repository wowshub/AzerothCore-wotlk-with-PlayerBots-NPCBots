# mod-reborn-caravan (CART1A): rideable road caravan between Goldshire and Northshire
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/mod_reborn_caravan_loader.cpp")
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/RebornCaravan.cpp")

AC_ADD_SCRIPT_LOADER("mod_reborn_caravan" "${CMAKE_CURRENT_LIST_DIR}/src/loader.h")
