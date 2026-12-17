-- reset talents in game first
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=30851;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=29951;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7598;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=12546;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=4589;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7577;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7586;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=20 WHERE node_id=4552;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=30853;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=31213;
UPDATE reborn_wh_t2_node_def SET cap=0, min_level=10 WHERE node_id=7579;
SELECT node_id,cap,min_level FROM reborn_wh_t2_node_def WHERE node_id IN (30851,29951,7598,12546,4589,7577,7586,4552,30853,31213,7579);
