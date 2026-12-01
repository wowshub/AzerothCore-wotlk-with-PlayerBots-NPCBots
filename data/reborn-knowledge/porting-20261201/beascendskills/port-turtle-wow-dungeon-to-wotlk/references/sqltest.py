# -*- coding: utf-8 -*-
"""Throw-away private MySQL (own empty data dir, 127.0.0.1:3399): build the touched tables from the core source tree,
then run the TWCG2A SQL twice, check the counts, run the undo. Never connects to the game database."""
import os, re, sys, glob, shutil, subprocess, time

SRVBIN = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendserver\wowshub_playerbot_npcbot_newrace20261122Ascend\mysql-8.0.31-winx64\bin'
CORE = r'D:\000rebornWOW\000RebornWOWHighForkPRO\beascendcode\AzerothCore-wotlk-with-PlayerBots-NPCBots\data\sql'
ROOT = r'D:\_vm\sqltest'
OUT = r'D:\_zsdc\tw\out4'
PORT = '3399'
TABLES = ['item_template', 'creature_loot_template', 'skinning_loot_template', 'pickpocketing_loot_template', 'reference_loot_template',
          'gameobject_loot_template', 'creature_immunities', 'creature_template', 'creature_template_model', 'creature_equip_template',
          'creature_template_addon', 'smart_scripts', 'creature_text', 'creature', 'creature_addon', 'waypoint_data', 'gameobject_template',
          'gameobject', 'quest_template', 'quest_template_addon', 'quest_offer_reward', 'quest_request_items', 'creature_queststarter',
          'creature_questender', 'dungeon_access_template', 'areatrigger']
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(ROOT)
data = os.path.join(ROOT, 'data')
base_args = ['--no-defaults', '--datadir=' + data, '--basedir=' + os.path.dirname(SRVBIN)]
r = subprocess.run([os.path.join(SRVBIN, 'mysqld.exe')] + base_args + ['--initialize-insecure'], capture_output=True, timeout=300)
assert r.returncode == 0, r.stderr[-2000:]
server = subprocess.Popen([os.path.join(SRVBIN, 'mysqld.exe')] + base_args + ['--port=' + PORT, '--bind-address=127.0.0.1', '--mysqlx=OFF',
                                                                             '--secure-file-priv=', '--console'],
                          stdout=open(os.path.join(ROOT, 'mysqld.log'), 'wb'), stderr=subprocess.STDOUT)
cli = [os.path.join(SRVBIN, 'mysql.exe'), '--no-defaults', '-h127.0.0.1', '-P' + PORT, '-uroot', '--default-character-set=utf8mb4']


def run(sql, db='w', force=False):
    p = subprocess.run(cli + (['--force'] if force else []) + ([db] if db else []), input=sql.encode('utf-8'), capture_output=True, timeout=600)
    return p.returncode, p.stdout.decode('utf-8', 'replace'), p.stderr.decode('utf-8', 'replace')


def statements(text):
    """split a dump into statements, respecting quoted strings"""
    out, buf, qc, i = [], [], '', 0
    while i < len(text):
        c = text[i]
        if qc:
            buf.append(c)
            if c == '\\' and i + 1 < len(text):
                buf.append(text[i + 1]); i += 2; continue
            if c == qc:
                qc = ''
        elif c in '\'"`':
            qc = c; buf.append(c)
        elif text.startswith('--', i) or c == '#':
            j = text.find('\n', i); i = len(text) if j < 0 else j; continue
        elif text.startswith('/*', i):
            j = text.find('*/', i); i = j + 2; continue
        elif c == ';':
            out.append(''.join(buf).strip()); buf = []
        else:
            buf.append(c)
        i += 1
    out.append(''.join(buf).strip())
    return [s for s in out if s]


try:
    for _ in range(120):
        if run('SELECT 1;', None)[0] == 0:
            break
        time.sleep(1)
    assert run('CREATE DATABASE w CHARACTER SET utf8mb4;', None)[0] == 0
    for t in TABLES:
        p = os.path.join(CORE, 'base', 'db_world', t + '.sql')
        if os.path.isfile(p):
            text = open(p, encoding='utf-8', errors='replace').read()
            m = re.search(r'CREATE TABLE `%s`.*?\n\)[^;]*;' % t, text, re.S)
            rc, _, err = run(m.group(0))
            assert rc == 0, (t, err)
    files = []
    for d in ('archive', 'updates', 'custom'):
        files += glob.glob(os.path.join(CORE, d, 'db_world', '**', '*.sql'), recursive=True)
    files = sorted(files, key=lambda p: (0 if (os.sep + 'archive' + os.sep) in p else 2 if (os.sep + 'custom' + os.sep) in p else 1, os.path.basename(p)))
    applied = failed = 0
    for p in files:
        text = open(p, encoding='utf-8', errors='replace').read()
        if not any(t in text for t in TABLES):
            continue
        for s in statements(text):
            m = re.match(r'(?is)\s*(ALTER TABLE|CREATE TABLE(?: IF NOT EXISTS)?|DROP TABLE(?: IF EXISTS)?|RENAME TABLE)\s+`?(\w+)`?', s)
            if m and m.group(2) in TABLES:
                rc = run(s + ';')[0]
                applied += rc == 0
                failed += rc != 0
    print('core update files', len(files), 'structure statements applied', applied, 'refused', failed)
    have = run('SHOW TABLES;')[1].split()
    missing = [t for t in TABLES if t not in have]
    print('missing tables', missing)
    # the rows TWCG1A made that this file updates
    run("INSERT INTO areatrigger (entry,map,x,y,z,radius,length,width,height,orientation) VALUES (9402,1,1689.78,-1272.15,161.678,3.5,0,0,0,0);"
        "INSERT INTO gameobject_template (entry,type,displayId,name,size) VALUES (9128610,5,672,'g',1),(9128611,5,672,'l',1);"
        "INSERT INTO gameobject (guid,id,map,spawnMask,phaseMask,position_x,position_y,position_z,orientation,rotation0,rotation1,rotation2,rotation3,spawntimesecs,animprogress,state,Comment) VALUES"
        " (7,9128610,1,1,1,1689.78,-1272.15,161.678,2.96,0,0,0.99,0.08,120,255,1,'TWCG1A portal entrance');"
        "INSERT INTO creature_template (entry,name,npcflag) VALUES (4218,'a',17),(11720,'b',2),(11749,'c',0);")
    sql = open(os.path.join(OUT, '01_world_twcg2a_v1.sql'), encoding='utf-8').read()
    for k in (1, 2):
        rc, out, err = run(sql)
        print('run', k, 'exit', rc)
        print(out[-1200:])
        if err.strip():
            print('ERR', err[:3000])
        assert rc == 0
    print(run('SELECT COUNT(*), COUNT(DISTINCT guid), MIN(guid), MAX(guid) FROM creature;'
              'SELECT type, COUNT(*) FROM (SELECT QuestRequired AS type FROM creature_loot_template) x GROUP BY type;'
              'SELECT entry, name, HealthModifier, DamageModifier, lootid, CreatureImmunitiesId, AIName FROM creature_template WHERE entry=9280110;'
              'SELECT * FROM areatrigger WHERE entry=9402; SELECT size FROM gameobject_template WHERE entry=9128610;'
              'SELECT entryorguid,id,event_type,event_param1,event_param2,event_param3,event_param4,event_param5,action_type,action_param1,action_param2,action_param3,target_type,comment FROM smart_scripts WHERE entryorguid IN (9280107,9280109) ORDER BY entryorguid,id;')[1])
    rc, out, err = run(open(os.path.join(OUT, '02_undo_world_twcg2a_v1.sql'), encoding='utf-8').read())
    print('undo exit', rc, err[:1500])
    print(run('SELECT (SELECT COUNT(*) FROM creature), (SELECT COUNT(*) FROM creature_template), (SELECT COUNT(*) FROM item_template), (SELECT COUNT(*) FROM smart_scripts), (SELECT COUNT(*) FROM gameobject), (SELECT COUNT(*) FROM creature_loot_template);')[1])
    rc = run(sql)[0]
    print('apply after undo exit', rc)
finally:
    subprocess.run([os.path.join(SRVBIN, 'mysqladmin.exe'), '--no-defaults', '-h127.0.0.1', '-P' + PORT, '-uroot', 'shutdown'], capture_output=True, timeout=120)
    try:
        server.wait(60)
    except Exception:
        server.kill()
    print('private database stopped')
