// WOW64BODY1I. Identical on client/server. Visual-only, bounded candidate policy.
#ifndef REBORN_BODY_SHAPE_POLICY_H
#define REBORN_BODY_SHAPE_POLICY_H
#include "BodyShapeWire.h"
#include <cmath>
namespace RebornBodyShape {
inline constexpr int Limit = 35; // slider units, not percentage of world scale
inline constexpr uint32_t CapabilityMagic = 0x31444252; // RBD1; separate from BSE1 data
inline constexpr uint32_t FooterMagic = 0x31484252; // RBH1; never consume donor BSH1 accidentally
inline constexpr uint32_t WorldOpcode = 0x523;
// Candidate identities only. Each actual model must also pass native bone/profile support.
// Dual-form race 124 is enabled only for audited wolf-model bones.
// Current-model Supported() still gates every slider; human form remains a separate visual.
inline bool LegacyRaceAllowed(uint32_t race) {
    switch (race) {
    case 1: case 2: case 3: case 4: case 5: case 6: case 7: case 8: case 10: case 11:
    // BODY1G: existing single-form identities; do not substitute donor race IDs.
    // Runtime Supported() still filters each slider by the loaded model's key bones,
    // named face regions and exact audited mesh profile. No unknown-race fallback.
    case 9: case 12: case 13: case 14: case 15: case 17: case 18: case 19:
    case 20: case 21: case 22: case 23: case 26: case 36: case 39: case 40: case 49:
    case 43: case 52: case 57: case 66: case 80: case 108: return true;
    default: return false;
    }
}
// Generated from the live model audit; zero means unavailable. No new mesh profiles.
struct ModelPolicy { uint32_t race, sex; uint8_t limits[CharacterBodyShape::AssignedSlots]; };
inline constexpr ModelPolicy Models[] = {
    {24, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\FelOrc\Male\FelOrcMale.m2
    {24, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\FelOrc\Female\FelOrcFemale.m2
    {25, 0, {0,0,10,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // CHARACTER\Naga_\Male\Naga_Male.m2
    {25, 1, {0,0,10,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // CHARACTER\Naga_\Female\Naga_Female.m2
    {28, 0, {0,0,0,0,0,10,10,10,0,10,10,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Tuskarr\Male\TuskarrMale.m2
    {28, 1, {0,0,0,0,0,10,10,10,0,10,10,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Tuskarr\Male\TuskarrMale.m2
    {29, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // CHARACTER\ForestTroll\Male\ForestTrollMale.m2
    {29, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // CHARACTER\ForestTroll\Male\ForestTrollMale.m2
    {30, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Taunka\Male\TaunkaMale.m2
    {30, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Taunka\Male\TaunkaMale.m2
    {31, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\NorthrendSkeleton\Male\NorthrendSkeletonMale.m2
    {31, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\NorthrendSkeleton\Male\NorthrendSkeletonMale.m2
    {32, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\IceTroll\Male\IceTrollMale.m2
    {32, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\IceTroll\Male\IceTrollMale.m2
    {33, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Goblin\Male\GoblinMale.m2
    {33, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Goblin\Female\GoblinFemale.m2
    {34, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // Character\Orc\Male\orcmale_hd.m2
    {34, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // Character\Orc\Female\orcfemale_hd.m2
    {35, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // CHARACTER\Skeleton\Male\SkeletonMale.m2
    {37, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Ogre\Female\OgreMagePC.m2
    {37, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Ogre\Female\OgreMagePC.m2
    {41, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10}}, // Character\DrakkariTroll\Male\DrakkariTrollMale.m2
    {41, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // Character\DrakkariTroll\FeMale\DrakkariTrollFemale.m2
    {50, 0, {0,0,0,10,0,0,0,0,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Furbolg\FurbolgRace.m2
    {50, 1, {0,0,0,10,0,0,0,0,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Furbolg\FurbolgRace.m2
    {51, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Gnome\Male\GnomeMale.m2
    {51, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Gnome\Female\GnomeFemale.m2
    {56, 0, {0,0,10,10,10,10,10,10,10,10,10,10,10,10,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Harpy\Female\HarpyFemale.m2
    {56, 1, {0,0,10,10,10,10,10,10,10,10,10,10,10,10,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Harpy\Female\HarpyFemale.m2
    {67, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\mechagnome\native\male\mechagnomemale.m2
    {67, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\mechagnome\native\female\mechagnomefemale.m2
    {68, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\earthen\native\male\earthendwarfmale.m2
    {68, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\earthen\native\female\earthendwarffemale.m2
    {73, 0, {0,0,0,0,0,0,0,0,0,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\LostOne\LostOnePlayer.m2
    {73, 1, {0,0,0,0,0,0,0,0,0,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\LostOne\LostOnePlayerF.m2
    {75, 0, {0,0,20,20,0,20,20,20,0,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,0,0,10,10,0,0,0}}, // custom\centaur\unknown\4036647.m2
    {75, 1, {0,0,20,20,0,20,20,20,0,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,0,0,10,10,0,0,0}}, // custom\centaur\unknown\4081379.m2
    {76, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Sporeling\SporelingPlayer.m2
    {76, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Sporeling\SporelingPlayerF.m2
    {78, 0, {0,0,10,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Jinyu\Male\JinyuMale.m2
    {78, 1, {0,0,10,10,10,10,10,10,10,10,10,10,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Jinyu\Female\JinyuFemale.m2
    {79, 0, {0,0,10,10,0,10,0,0,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Arakkoa\Male\ArakkoaMale.m2
    {79, 1, {0,0,10,10,10,10,10,10,10,10,10,10,10,10,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Arakkoa\Female\ArakkoaFemale.m2
    {83, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,0,0,10,10,10,10,10,10,10,10,10,10,0,0,0,0,0,0,0}}, // custom\gnoll\native\gnoll.m2
    {83, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,0,0,10,10,10,10,10,10,10,10,10,10,0,0,0,0,0,0,0}}, // custom\gnoll\native\gnoll.m2
    {84, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\StormforgedVrykul\StormforgedPlayerMale.m2
    {84, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\IronVrykulFemale2\StormforgedPlayerFemale.m2
    {85, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Ogre\Female\TwoHeadedOgre.m2
    {85, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\Ogre\Female\TwoHeadedOgre.m2
    {86, 0, {0,0,10,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\NerubianEvolvedBoss\SurekiPlayerMale.m2
    {86, 1, {0,0,10,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\NerubianEvolved\SurekiPlayerFemale.m2
    {87, 0, {0,0,10,10,0,10,0,0,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\FacelessOne\FacelessPlayer.m2
    {87, 1, {0,0,10,10,0,10,0,0,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\FacelessOne\FacelessPlayer.m2
    {88, 0, {0,0,0,10,0,0,0,0,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\QuirajBattleguard\QirajiMale.m2
    {88, 1, {0,0,0,10,0,0,0,0,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\QuirajBattleguard\QirajiFemale.m2
    {89, 0, {0,0,0,10,0,0,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Dreadlord\DreadlordPlayerFemale.m2
    {89, 1, {0,0,0,10,0,0,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Dreadlord\DreadlordPlayerFemaleF.m2
    {90, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Banshee\BansheePlayer.m2
    {90, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Banshee\BansheePlayer.m2
    {91, 0, {0,0,20,20,0,20,20,20,20,20,20,20,20,20,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\TitanMale2\TitanPlayerMale.m2
    {91, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\TitanFemale\TitanPlayerFemale.m2
    {92, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // Creature\CrackElfMale2\WretchedPlayerMale.m2
    {92, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // Creature\CrackElfFemale2\WretchedPlayerFemale.m2
    {93, 0, {0,0,20,20,0,20,20,20,20,20,20,20,20,20,15,15,15,15,0,0,0,0,0,0,0,0,0,10,10,10,0,0,10,10,0,0,0}}, // Creature\Fungarian\FungarianPlayer.m2
    {93, 1, {0,0,20,20,0,20,20,20,20,20,20,20,20,20,15,15,15,15,0,0,0,0,0,0,0,0,0,10,10,10,0,0,10,10,0,0,0}}, // Creature\Fungarian\FungarianPlayerF.m2
    {96, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\thintwins\native\male\thintwinsmale.m2
    {96, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\thintwins\native\male\thintwinsmale.m2
    {97, 0, {0,0,10,10,10,10,10,10,10,10,10,10,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\saberon\native\saberon.m2
    {97, 1, {0,0,10,10,10,10,10,10,10,10,10,10,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\saberon\native\saberon.m2
    {98, 0, {0,0,20,20,0,20,20,20,20,20,20,20,20,20,15,15,15,15,0,0,10,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\drakonid\native\drakonid.m2
    {98, 1, {0,0,20,20,0,20,20,20,20,20,20,20,20,20,15,15,15,15,0,0,10,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\drakonid\native\drakonid.m2
    {99, 0, {0,0,10,10,10,10,10,10,0,10,10,10,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\tarasek\creature\tarasek\tarasek.m2
    {99, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,0,0,10,10,0,0,0}}, // custom\kobold\koboldfemale.m2
    {101, 0, {0,0,20,20,0,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,0,0,10,10,0,0,0}}, // custom\venthyr\native\vampire_male.m2
    {101, 1, {0,0,20,20,0,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,0,0,10,10,0,0,0}}, // custom\venthyr\native\vampire_female.m2
    {102, 0, {0,0,20,20,0,20,20,20,0,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,0,0,10,10,0,0,0}}, // custom\centaur\unknown\4036647.m2
    {102, 1, {0,0,20,20,0,20,20,20,0,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,0,0,10,10,0,0,0}}, // custom\centaur\unknown\4081379.m2
    {103, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\grummle\native\grummle.m2
    {103, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\grummle\native\grummle.m2
    {104, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\slimegiant\unknown\3490792.m2
    {104, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\slimegiant\unknown\3490792.m2
    {106, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,10,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\mantid\mt00\mantid.m2
    {106, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,10,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\mantid\mt00\mantid.m2
    {110, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\vorkai\fmm\faunmale.m2
    {110, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // custom\vorkai\fnf00\faunfemale.m2
    {112, 0, {0,0,20,20,0,20,20,20,0,20,20,20,20,20,0,0,15,15,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\hozen\unknown\536927.m2
    {112, 1, {0,0,20,20,0,20,20,20,0,20,20,20,20,20,0,0,15,15,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\hozen\unknown\536927.m2
    {113, 0, {0,0,10,10,0,10,10,10,10,10,10,10,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Lich2\LichPlayerMale.m2
    {113, 1, {0,0,10,10,0,10,10,10,0,10,10,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\TrollLich\LichPlayerFemale.m2
    {119, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\MoargEngineer\MoargPlayerMale.m2
    {119, 1, {0,0,0,10,0,0,0,0,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\MoargMinion2\MoargPlayerFemale.m2
    {120, 0, {0,0,0,10,0,0,10,10,0,0,0,0,0,0,0,0,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Nerubian\NerubianPlayerMale.m2
    {120, 1, {0,0,10,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\NerubianPriest2\NerubianPlayerFemale.m2
    {123, 0, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\Mogu\MoguPlayerMale.m2
    {123, 1, {0,0,0,10,0,10,10,10,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Creature\MoguFemale\MoguPlayerFemale.m2
    {124, 0, {0,0,0,10,0,10,10,0,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\RebornAlphaWorgen\Male\WorgenMale.m2
    {124, 1, {0,0,0,10,0,10,10,0,0,10,10,0,0,0,15,15,15,15,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // Character\RebornAlphaWorgen\Female\WorgenFemale.m2
    {125, 0, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // Character\Tauren\Male\taurenmale_hd.m2
    {125, 1, {0,0,20,20,20,20,20,20,20,20,20,20,20,20,15,15,15,15,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,0,0,0}}, // Character\Tauren\Female\taurenfemale_hd.m2
    {126, 0, {0,0,10,0,0,10,10,10,0,10,10,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}}, // custom\snagtooth\snagtooth.m2; only present key bones 54,2/3,0/1,4
};
inline int SlotLimit(uint32_t race,uint32_t sex,size_t slot) {
    if(sex>1 || slot>=CharacterBodyShape::AssignedSlots) return 0;
    if(LegacyRaceAllowed(race)) return Limit;
    for(const auto& m:Models) if(m.race==race && m.sex==sex) return m.limits[slot];
    return 0;
}
inline bool ModelAllowed(uint32_t race,uint32_t sex) {
    for(size_t i=0;i<CharacterBodyShape::AssignedSlots;++i) if(SlotLimit(race,sex,i)>0) return true;
    return false;
}
inline bool RaceAllowed(uint32_t race) { return ModelAllowed(race,0)||ModelAllowed(race,1); }
inline bool Valid(const CharacterBodyShape::Values& values) {
    if (!CharacterBodyShape::Valid(values)) return false;
    for (int v : values) if (v < -Limit || v > Limit) return false;
    return true;
}
inline bool ValidFor(uint32_t race,uint32_t sex,const CharacterBodyShape::Values& values) {
    if(!ModelAllowed(race,sex) || !Valid(values)) return false;
    for(size_t i=0;i<CharacterBodyShape::AssignedSlots;++i) {
        const int cap=SlotLimit(race,sex,i);
        if(values[i]<-cap || values[i]>cap) return false;
    }
    return true;
}
inline bool Quantize(double value,bool mesh,int8_t& out) {
    if (!std::isfinite(value)) return false;
    const double low = mesh ? 0.0 : -double(Limit)/100.0;
    const double high = double(Limit)/100.0;
    if(value<low || value>high) return false;
    out=static_cast<int8_t>(std::lround(value*100.0)); return true;
}
template<class Packet> bool ReadTail(Packet& packet,bool& present,CharacterBodyShape::Values& output) {
    present=false;
    const size_t read=packet.rpos(),size=packet.size();
    if(read>size) return false;
    if(size-read<4) return true;
    const uint8_t* tail=packet.contents()+size-4;
    const uint32_t magic=uint32_t(tail[0])|(uint32_t(tail[1])<<8)|(uint32_t(tail[2])<<16)|(uint32_t(tail[3])<<24);
    if(magic!=FooterMagic) return true;
    if(size-read<CharacterBodyShape::FooterSize) return false;
    CharacterBodyShape::Values value{};
    if(!CharacterBodyShape::ReadPayload(packet.contents()+size-CharacterBodyShape::FooterSize,
        CharacterBodyShape::PayloadSize,value) || !Valid(value)) return false;
    packet.resize(size-CharacterBodyShape::FooterSize);packet.rpos(read);
    output=value;present=true;return true;
}
}
#endif
