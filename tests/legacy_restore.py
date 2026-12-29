"""Exercise the exact baseline schema from local Git with synthetic records."""
import subprocess
import sqlite3
from contextlib import closing
from pathlib import Path

import test_app
from config import settings
from database.sqlite import init_schema
from database.snapshot import snapshot

legacy = test_app.root/'before.db'
settings.database_path=str(legacy)
source=subprocess.check_output(['git','show','84bcb7f:backend/database/sqlite.py'],text=True)
schema=source.split('conn.executescript("""',1)[1].split('"""',1)[0]
with closing(sqlite3.connect(legacy)) as db:
    db.executescript(schema)
    for i in ('1','2'):
        db.execute('INSERT INTO users(id,email,password_hash) VALUES(?,?,?)',(i,i+'@example.org','fixture'))
        db.execute('INSERT INTO tasks(id,user_id,title,urgency,deadline) VALUES(?,?,?,?,?)',
                   (i,i,'历史',0,'2025-01-01T09:00'))
        db.execute('INSERT INTO subtasks(id,task_id,text,done,sort_order) VALUES(?,?,?,?,?)',(i,i,'步骤',1,2))
    db.commit()


def read(path):
    with closing(sqlite3.connect(path)) as db:
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        return [db.execute('SELECT * FROM '+name+' ORDER BY id').fetchall() for name in ('users','tasks','subtasks')]


before=read(legacy)
init_schema()
init_schema()
backup,=legacy.parent.glob('before.db.before-actent-*')
restored=legacy.parent/'restored.db'
snapshot(backup,restored)
assert read(legacy)==before==read(restored)
print('PASS 84bcb7f two owners, two tasks, two subtasks, full row equality, repeat migration, one backup, FK and restore')
