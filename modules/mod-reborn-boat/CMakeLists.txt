# mod-reborn-boat (BOAT1A): drivable longboat trial
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/mod_reborn_boat_loader.cpp")
AC_ADD_SCRIPT("${CMAKE_CURRENT_LIST_DIR}/src/RebornBoat.cpp")

AC_ADD_SCRIPT_LOADER("mod_reborn_boat" "${CMAKE_CURRENT_LIST_DIR}/src/loader.h")
