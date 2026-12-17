-- WHNODE1A: run on the CHARACTERS database (the one holding reborn_wh_t2_node_def).
UPDATE reborn_wh_t2_node_def SET cap=1, min_level=13 WHERE node_id=7097;
UPDATE reborn_wh_t2_node_def SET cap=1, min_level=10 WHERE node_id=29950;
UPDATE reborn_wh_t2_node_def SET cap=1, min_level=15 WHERE node_id=7569;
UPDATE reborn_wh_t2_node_def SET cap=1, min_level=25 WHERE node_id=7584;
SELECT node_id,cap,ae,te,min_level FROM reborn_wh_t2_node_def WHERE node_id IN (7097,29950,7569,7584);
