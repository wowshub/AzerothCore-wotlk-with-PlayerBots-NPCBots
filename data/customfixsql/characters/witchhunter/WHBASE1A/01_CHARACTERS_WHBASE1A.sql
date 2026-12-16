-- WHBASE1A, CHARACTERS database. Run with worldserver stopped. Safe to run again.
-- Creates reborn_wh_t2_* and copies existing witch hunter talents from reborn_wh_t1_*; t1 is not modified.
CREATE TABLE IF NOT EXISTS reborn_wh_t2_state(
  guid INT UNSIGNED NOT NULL PRIMARY KEY, account INT UNSIGNED NOT NULL,
  revision INT UNSIGNED NOT NULL DEFAULT 0, spec TINYINT UNSIGNED NOT NULL DEFAULT 0) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS reborn_wh_t2_nodes(
  guid INT UNSIGNED NOT NULL, node_id INT UNSIGNED NOT NULL, `rank` TINYINT UNSIGNED NOT NULL,
  PRIMARY KEY(guid,node_id)) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS reborn_wh_t2_intents(
  op_key VARCHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  guid INT UNSIGNED NOT NULL, account INT UNSIGNED NOT NULL, expected_revision INT UNSIGNED NOT NULL,
  old_sig VARCHAR(4096) NOT NULL, target_rows TEXT NOT NULL, kind TINYINT UNSIGNED NOT NULL,
  level_snapshot TINYINT UNSIGNED NOT NULL, cost INT UNSIGNED NOT NULL, money_before INT UNSIGNED NOT NULL,
  status TINYINT UNSIGNED NOT NULL DEFAULT 0, outcome TINYINT UNSIGNED NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, KEY ix_wh_t2_pending(guid,status)) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS reborn_wh_t2_node_def(
  node_id INT UNSIGNED NOT NULL PRIMARY KEY, cap TINYINT UNSIGNED NOT NULL, ae TINYINT UNSIGNED NOT NULL,
  te TINYINT UNSIGNED NOT NULL, min_level TINYINT UNSIGNED NOT NULL) ENGINE=InnoDB;

INSERT INTO reborn_wh_t2_node_def(node_id,cap,ae,te,min_level) VALUES
(6413,1,1,0,10),
(6415,2,1,0,10),
(6457,1,1,0,10),
(7424,1,1,0,10),
(7451,1,1,0,10),
(7588,1,1,0,10),
(11218,1,1,0,10),
(29150,1,1,0,10),
(34538,2,1,0,10),
(34592,1,1,0,10),
(4010,0,0,0,10),
(4134,0,0,1,10),
(4135,0,0,1,10),
(4324,0,0,0,40),
(4325,0,0,0,50),
(5076,0,0,1,10),
(5678,0,0,1,10),
(6615,0,0,1,10),
(6856,0,0,1,10),
(7075,0,0,1,10),
(7077,0,0,1,10),
(7078,0,0,1,10),
(7456,0,0,1,10),
(7458,0,0,1,10),
(7459,0,0,1,10),
(7460,0,0,1,10),
(7461,0,0,1,10),
(7852,0,0,1,10),
(9303,0,0,0,20),
(9750,0,0,1,10),
(11171,0,0,1,10),
(12259,0,0,1,10),
(12303,0,0,0,30),
(29156,0,0,1,10),
(29277,0,0,1,10),
(29371,0,0,1,10),
(29372,0,0,1,10),
(29373,0,0,1,10),
(30071,0,0,1,10),
(30133,0,0,1,10),
(30732,0,0,1,10),
(30739,0,0,1,10),
(30748,0,0,1,10),
(31160,0,0,1,10),
(34561,0,0,1,10),
(34564,0,0,1,10),
(34570,0,0,1,10),
(34572,0,0,1,10),
(34573,0,0,1,10),
(4011,0,0,0,10),
(4367,0,0,0,40),
(6334,0,0,1,10),
(6379,0,0,1,10),
(6411,0,0,1,10),
(6858,0,0,1,10),
(7414,0,0,1,10),
(7415,0,0,1,10),
(7416,0,0,1,10),
(7417,0,0,1,10),
(7418,0,0,1,10),
(7420,0,0,1,10),
(7422,0,0,1,10),
(7427,0,0,1,10),
(7430,0,0,1,10),
(7875,0,0,1,10),
(8005,0,0,1,10),
(9306,0,0,0,20),
(9307,0,0,0,30),
(9414,0,0,1,10),
(9967,0,0,0,50),
(17414,0,0,0,10),
(29159,0,0,1,10),
(29161,0,0,1,10),
(29162,0,0,1,10),
(29163,0,0,1,10),
(29984,0,0,1,10),
(30185,0,0,1,10),
(30186,0,0,1,10),
(30188,0,0,1,10),
(30396,0,0,1,10),
(31161,0,0,1,10),
(34524,0,0,1,10),
(34527,0,0,1,10),
(34528,0,0,1,10),
(34530,0,0,1,10),
(34531,0,0,1,10),
(34532,0,0,1,10),
(34540,0,0,1,10),
(4012,0,0,0,10),
(4317,0,0,0,30),
(4318,0,0,0,50),
(4319,0,0,0,40),
(4589,0,0,1,10),
(5393,0,0,1,10),
(6610,0,0,1,10),
(6614,0,0,1,10),
(6618,0,0,1,10),
(6625,0,0,1,10),
(6857,0,0,1,10),
(7063,0,0,1,10),
(7066,0,0,1,10),
(7068,0,0,1,10),
(7074,0,0,1,10),
(7096,0,0,1,10),
(7097,0,0,1,10),
(7598,0,0,1,10),
(7599,0,0,1,10),
(7601,0,0,1,10),
(7604,0,0,1,10),
(7605,0,0,1,10),
(11197,0,0,1,10),
(11393,0,0,1,10),
(12263,0,0,1,10),
(12546,0,0,1,10),
(12852,0,0,0,20),
(29901,0,0,1,10),
(29907,0,0,1,10),
(29950,0,0,1,10),
(29951,0,0,1,10),
(29953,0,0,1,10),
(29988,0,0,1,10),
(30851,0,0,1,10),
(34541,0,0,1,10),
(34544,0,0,1,10),
(34545,0,0,1,10),
(34546,0,0,1,10),
(34547,0,0,1,10),
(34550,0,0,1,10),
(6325,0,1,0,10),
(6326,0,1,0,10),
(6417,0,1,0,10),
(6529,0,1,0,10),
(6622,0,1,0,10),
(7093,0,1,0,10),
(7095,0,1,0,10),
(7482,0,1,0,10),
(9415,0,1,0,10),
(9417,0,1,0,10),
(29952,0,1,0,10),
(29986,0,1,0,10),
(30187,0,1,0,10),
(30736,0,1,0,10),
(30738,0,1,0,10),
(31006,0,1,0,10),
(34555,0,1,0,10),
(34556,0,1,0,10),
(34557,0,1,0,10),
(34558,0,1,0,10),
(34560,0,1,0,10),
(34583,0,1,0,10),
(34587,0,1,0,10),
(34588,0,1,0,10),
(34593,0,1,0,10),
(34595,0,1,0,10),
(4550,0,0,0,30),
(4552,0,0,0,20),
(6613,0,0,1,10),
(7061,0,0,1,10),
(7064,0,0,1,10),
(7553,0,0,0,10),
(7569,0,0,1,10),
(7571,0,0,1,10),
(7574,0,0,1,10),
(7575,0,0,1,10),
(7577,0,0,1,10),
(7579,0,0,1,10),
(7580,0,0,0,40),
(7582,0,0,1,10),
(7583,0,0,1,10),
(7584,0,0,1,10),
(7585,0,0,1,10),
(7586,0,0,1,10),
(7587,0,0,1,10),
(7589,0,0,1,10),
(7590,0,0,1,10),
(7591,0,0,1,10),
(7592,0,0,1,10),
(7594,0,0,1,10),
(7595,0,0,1,10),
(7596,0,0,1,10),
(7597,0,0,1,10),
(7630,0,0,1,10),
(7633,0,0,1,10),
(9580,0,0,0,50),
(9751,0,0,1,10),
(11375,0,0,1,10),
(29904,0,0,1,10),
(29947,0,0,1,10),
(29949,0,0,1,10),
(30661,0,0,1,10),
(30853,0,0,1,10),
(31213,0,0,1,10)
ON DUPLICATE KEY UPDATE cap=VALUES(cap),ae=VALUES(ae),te=VALUES(te),min_level=VALUES(min_level);

DROP PROCEDURE IF EXISTS reborn_wht2_prepare;
DROP PROCEDURE IF EXISTS reborn_wht2_apply;
DROP PROCEDURE IF EXISTS reborn_wht2_recover;
DROP PROCEDURE IF EXISTS reborn_wht2_migrate;
DELIMITER $$
CREATE PROCEDURE reborn_wht2_prepare(IN p_key VARCHAR(64),IN p_guid INT UNSIGNED,IN p_account INT UNSIGNED,
 IN p_revision INT UNSIGNED,IN p_rows TEXT,IN p_kind INT UNSIGNED,IN p_level INT UNSIGNED,IN p_money INT UNSIGNED)
BEGIN
 DECLARE v_account INT UNSIGNED DEFAULT 0; DECLARE v_class INT UNSIGNED DEFAULT 0; DECLARE v_revision INT UNSIGNED DEFAULT 0;
 DECLARE v_sig VARCHAR(4096) DEFAULT ''; DECLARE v_rows INT DEFAULT 0; DECLARE v_ids INT DEFAULT 0; DECLARE v_bad INT DEFAULT 0;
 DECLARE v_ae INT DEFAULT 0; DECLARE v_te INT DEFAULT 0; DECLARE v_lost INT DEFAULT 0; DECLARE v_saved INT DEFAULT 0;
 DECLARE v_cost INT UNSIGNED DEFAULT 0;
 DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_account=0;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK;RESIGNAL;END;
 START TRANSACTION;
 SELECT account,class INTO v_account,v_class FROM characters WHERE guid=p_guid FOR UPDATE;
 IF v_account<>p_account OR v_account=0 OR v_class<>15 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: actor mismatch'; END IF;
 INSERT IGNORE INTO reborn_wh_t2_state(guid,account) VALUES(p_guid,p_account);
 SELECT account,revision INTO v_account,v_revision FROM reborn_wh_t2_state WHERE guid=p_guid FOR UPDATE;
 IF v_account<>p_account OR v_revision<>p_revision OR v_revision>=1999999999
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: stale state'; END IF;
 SELECT COALESCE(GROUP_CONCAT(node_id,':',`rank` ORDER BY node_id),''),COUNT(*) INTO v_sig,v_saved FROM reborn_wh_t2_nodes WHERE guid=p_guid;
 SELECT COUNT(*),COUNT(DISTINCT j.id),
   COALESCE(SUM(d.node_id IS NULL OR j.r<1 OR j.r>d.cap OR p_level<d.min_level),0),
   COALESCE(SUM(j.r*d.ae),0),COALESCE(SUM(j.r*d.te),0)
 INTO v_rows,v_ids,v_bad,v_ae,v_te
 FROM JSON_TABLE(p_rows,'$[*]' COLUMNS(id INT UNSIGNED PATH '$[0]', r INT PATH '$[1]')) j
 LEFT JOIN reborn_wh_t2_node_def d ON d.node_id=j.id;
 SELECT COUNT(*) INTO v_lost FROM reborn_wh_t2_nodes n
  LEFT JOIN JSON_TABLE(p_rows,'$[*]' COLUMNS(id INT UNSIGNED PATH '$[0]', r INT PATH '$[1]')) j ON j.id=n.node_id
  WHERE n.guid=p_guid AND (j.id IS NULL OR j.r<n.`rank`);
 IF p_kind>1 OR p_level<1 OR p_level>255 OR p_money>2147483647 OR p_key NOT REGEXP '^[0-9]+-[0-9]+-[0-9]+$'
  OR v_rows<>v_ids OR v_bad>0
  OR v_ae>IF(p_level<10,0,FLOOR((LEAST(p_level,80)-10)/2)+1)
  OR v_te>IF(p_level<11,0,FLOOR((LEAST(p_level,80)-11)/2)+1)
  OR (p_kind=0 AND v_lost>0) OR (p_kind=1 AND (v_rows<>0 OR v_saved=0))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: invalid build/budget/operation'; END IF;
 SET v_cost=IF(p_kind=1,100000,0);
 IF p_money<v_cost THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: insufficient gold'; END IF;
 IF EXISTS(SELECT 1 FROM reborn_wh_t2_intents WHERE guid=p_guid AND status<2)
  OR EXISTS(SELECT 1 FROM reborn_wh_t2_intents WHERE op_key=p_key)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: unresolved/replayed operation'; END IF;
 UPDATE characters SET money=p_money WHERE guid=p_guid;
 INSERT INTO reborn_wh_t2_intents(op_key,guid,account,expected_revision,old_sig,target_rows,kind,level_snapshot,cost,money_before)
 VALUES(p_key,p_guid,p_account,p_revision,v_sig,p_rows,p_kind,p_level,v_cost,p_money);
 COMMIT;
 SELECT 1 AS prepared;
END$$
CREATE PROCEDURE reborn_wht2_apply(IN p_key VARCHAR(64),IN p_guid INT UNSIGNED,IN p_account INT UNSIGNED)
BEGIN
 DECLARE v_account INT UNSIGNED DEFAULT 0; DECLARE v_class INT UNSIGNED DEFAULT 0; DECLARE v_revision INT UNSIGNED DEFAULT 0;
 DECLARE v_expected INT UNSIGNED DEFAULT 0; DECLARE v_state INT UNSIGNED DEFAULT 99;
 DECLARE v_old VARCHAR(4096) DEFAULT ''; DECLARE v_now VARCHAR(4096) DEFAULT ''; DECLARE v_rows TEXT;
 DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_account=0;
 -- Joins the native transaction containing SaveGoldToDB. No nested START/COMMIT here.
 SELECT account,class INTO v_account,v_class FROM characters WHERE guid=p_guid FOR UPDATE;
 IF v_account<>p_account OR v_account=0 OR v_class<>15 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: apply actor'; END IF;
 SELECT account,revision INTO v_account,v_revision FROM reborn_wh_t2_state WHERE guid=p_guid FOR UPDATE;
 IF v_account<>p_account THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: apply owner'; END IF;
 SELECT account,expected_revision,old_sig,target_rows,status INTO v_account,v_expected,v_old,v_rows,v_state
 FROM reborn_wh_t2_intents WHERE op_key=p_key AND guid=p_guid FOR UPDATE;
 SELECT COALESCE(GROUP_CONCAT(node_id,':',`rank` ORDER BY node_id),'') INTO v_now FROM reborn_wh_t2_nodes WHERE guid=p_guid;
 IF v_account<>p_account OR v_state<>0 OR v_revision<>v_expected OR v_revision>=1999999999 OR v_now<>v_old
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: apply stale/replay'; END IF;
 DELETE FROM reborn_wh_t2_nodes WHERE guid=p_guid;
 INSERT INTO reborn_wh_t2_nodes(guid,node_id,`rank`)
  SELECT p_guid,j.id,j.r FROM JSON_TABLE(v_rows,'$[*]' COLUMNS(id INT UNSIGNED PATH '$[0]', r INT PATH '$[1]')) j;
 UPDATE reborn_wh_t2_state SET revision=revision+1 WHERE guid=p_guid;
 UPDATE reborn_wh_t2_intents SET status=1 WHERE op_key=p_key;
END$$
CREATE PROCEDURE reborn_wht2_recover(IN p_guid INT UNSIGNED,IN p_account INT UNSIGNED,IN p_key VARCHAR(64))
BEGIN
 DECLARE v_account INT UNSIGNED DEFAULT 0; DECLARE v_class INT UNSIGNED DEFAULT 0; DECLARE v_count INT UNSIGNED DEFAULT 0;
 DECLARE v_key VARCHAR(64) DEFAULT ''; DECLARE v_status INT UNSIGNED DEFAULT 0; DECLARE v_outcome INT UNSIGNED DEFAULT 0;
 DECLARE v_before INT UNSIGNED DEFAULT 0; DECLARE v_cost INT UNSIGNED DEFAULT 0; DECLARE v_money INT UNSIGNED DEFAULT 0;
 DECLARE v_repaired INT UNSIGNED DEFAULT 0;
 DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_account=0;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK;RESIGNAL;END;
 START TRANSACTION;
 SELECT account,class INTO v_account,v_class FROM characters WHERE guid=p_guid FOR UPDATE;
 IF v_account<>p_account OR v_account=0 OR v_class<>15 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: recover actor'; END IF;
 IF p_key='' THEN
  SELECT COUNT(*) INTO v_count FROM reborn_wh_t2_intents WHERE guid=p_guid AND status<2;
  IF v_count>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: multiple unresolved receipts'; END IF;
  IF v_count=1 THEN SELECT op_key INTO v_key FROM reborn_wh_t2_intents WHERE guid=p_guid AND status<2 LIMIT 1; END IF;
 ELSE SET v_key=p_key; END IF;
 IF v_key<>'' THEN
  SELECT COUNT(*) INTO v_count FROM reborn_wh_t2_intents WHERE op_key=v_key AND guid=p_guid;
  IF v_count=1 THEN
   SELECT account,status,outcome,money_before,cost INTO v_account,v_status,v_outcome,v_before,v_cost
   FROM reborn_wh_t2_intents WHERE op_key=v_key AND guid=p_guid FOR UPDATE;
   IF v_account<>p_account THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: recover owner'; END IF;
   IF v_status<2 THEN
    SET v_outcome=IF(v_status=1,1,0); SET v_money=v_before-IF(v_outcome=1,v_cost,0);
    UPDATE characters SET money=v_money WHERE guid=p_guid;
    UPDATE reborn_wh_t2_intents SET status=2,outcome=v_outcome WHERE op_key=v_key;
    SET v_repaired=1;
   ELSE SET v_repaired=2;
   END IF;
  END IF;
 END IF;
 COMMIT;
 SELECT v_repaired AS repaired,v_outcome AS committed,v_money AS money;
END$$
CREATE PROCEDURE reborn_wht2_migrate()
BEGIN
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK;RESIGNAL;END;
 IF EXISTS(SELECT 1 FROM reborn_wh_t1_intents WHERE status<2)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='WHBASE1A: old talent operation unresolved; log that character in once with the old server'; END IF;
 START TRANSACTION;
 DROP TEMPORARY TABLE IF EXISTS wh_t2_new;
 CREATE TEMPORARY TABLE wh_t2_new SELECT s.guid,s.account,s.revision FROM reborn_wh_t1_state s
  LEFT JOIN reborn_wh_t2_state t ON t.guid=s.guid WHERE t.guid IS NULL AND s.schema_version=9;
 INSERT INTO reborn_wh_t2_nodes(guid,node_id,`rank`)
  SELECT n.guid,n.node_id,n.`rank` FROM reborn_wh_t1_nodes n JOIN wh_t2_new w ON w.guid=n.guid;
 INSERT INTO reborn_wh_t2_state(guid,account,revision) SELECT guid,account,revision FROM wh_t2_new;
 COMMIT;
 SELECT COUNT(*) AS migrated_characters FROM wh_t2_new;
 DROP TEMPORARY TABLE wh_t2_new;
END$$
DELIMITER ;
CALL reborn_wht2_migrate();
DROP PROCEDURE reborn_wht2_migrate;
