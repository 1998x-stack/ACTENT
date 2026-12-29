import os
import sys
import tempfile
import unittest
from pathlib import Path

tmp = tempfile.TemporaryDirectory()
root = Path(tmp.name)
os.environ.update(DATABASE_PATH=str(root/'app.db'), LOG_DIR=str(root/'logs'),
                  AUDIT_DIR=str(root/'audit'), JWT_SECRET='', DEEPSEEK_API_KEY='')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'backend'))
from main import app
from fastapi.testclient import TestClient
from database.sqlite import get_db, get_connection


class Application(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.client.__enter__()
        cls.addClassCleanup(cls.client.__exit__, None, None, None)
        for name in ('alice','bob'):
            body = dict(email=cls.__name__+name+'@example.org',password='test-fixture')
            r = cls.client.post('/api/auth/register', json=body)
            assert r.status_code == 200, r.text
            setattr(cls,name,{'Authorization':'Bearer '+r.json()['token']})

    def setUp(self):
        self.c = self.client
        self.c.headers.update(self.alice)
        self.tasks = '/api/tasks'
        self.item = dict(title='测试', urgency=0, deadline='2030-01-01T00:00:00Z',
                         reminder_at='2029-12-31T23:30:00Z',subtasks=[dict(text='第一步')])
        self.task = self.c.post(self.tasks,json=self.item).json()
        self.url = self.tasks+'/'+self.task['id']

    def test_nullable(self):
        r = self.c.put(self.url,json=dict(deadline=None,reminder_at=None)).json()
        self.assertEqual((r['deadline'],r['reminder_at']),(None,None))

    def test_subtasks(self):
        sub = dict(self.task['subtasks'][0],done=True)
        self.c.put(self.url,json=dict(subtasks=[sub]))
        self.assertEqual(self.c.get(self.url).json()['subtasks'],[sub])

    def test_isolation(self):
        self.assertEqual(self.task['urgency'],0)
        for method in ('get','delete','put'):
            self.assertEqual(self.c.request(method,self.url,headers=self.bob,json={}).status_code,404)
        self.assertEqual(self.c.get(self.tasks,headers={'Authorization':'Bearer invalid'}).status_code,401)

    def test_globals(self):
        self.assertEqual(self.c.post('/api/config/apikey',json={'key':'fixture'}).status_code,403)

    def test_naive(self):
        r=self.c.post(self.tasks,json=dict(title='日期',deadline='2030-01-01T09:00'))
        refresh=self.c.post(self.tasks+'/refresh')
        self.assertEqual((r.status_code,refresh.status_code),(422,200))

    def test_restore(self):
        self.c.post(self.url+'/complete')
        self.assertTrue(self.c.get(self.url).json()['completed'])
        self.assertFalse(self.c.put(self.url,json={'completed':False}).json()['completed'])
        self.c.delete(self.url)
        self.assertEqual(self.c.get(self.url).status_code,404)

    def test_queries(self):
        queries=[]
        def trace():
            db=get_connection()
            db.set_trace_callback(queries.append)
            try: yield db
            finally: db.close()
        app.dependency_overrides[get_db]=trace
        try: self.c.get(self.tasks)
        finally: app.dependency_overrides.clear()
        self.assertLessEqual(sum('FROM subtasks' in q for q in queries),1)

    def test_cors(self):
        r=self.c.options(self.tasks,headers={'Origin':'https://example.invalid','Access-Control-Request-Method':'POST'})
        self.assertNotIn('access-control-allow-origin',r.headers)

    def test_retry(self):
        headers={'Idempotency-Key':'draft'}
        r=self.c.post(self.tasks,json=self.item,headers=headers)
        self.assertEqual(r.status_code,201)
        self.assertEqual(self.c.post(self.tasks,json=self.item,headers=headers).json(),r.json())
        self.assertEqual(self.c.post(self.tasks,json=dict(title='不同'),headers=headers).status_code,409)

    def test_migration(self):
        item=dict(id='old',title='历史',urgency=0,deadline='2001-01-01T12:00',
                  createdAt='原始日期',subtasks=[dict(id='s',text='第一步',done=True,order=3)])
        path=self.tasks+'/migrate?workspace='
        for workspace,expected in [('A',1),('A',0),('B',1)]:
            r=self.c.post(path+workspace,json=[item]).json()
            self.assertEqual(r['migrated'],expected)
            if expected: self.assertEqual(r['ambiguous'],['old'])
        rows=[t for t in self.c.get(self.tasks).json() if t['title']=='历史']
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]['created_at'],'原始日期')
        self.assertEqual(rows[0]['subtasks'][0]['sort_order'],3)
        self.assertFalse(any(t['title']=='历史' for t in self.c.get(self.tasks,headers=self.bob).json()))

    def test_thresholds(self):
        from routers.tasks import calc_urgency, URGENCY_DECAY
        from datetime import datetime, timezone, timedelta
        now=datetime.now(timezone.utc)
        for seconds,level in URGENCY_DECAY:
            for offset,expected in [(1,level),(0,min(12,level+1))]:
                self.assertEqual(calc_urgency((now+timedelta(seconds=seconds+offset)).isoformat(),now),expected)
        self.assertIsNone(calc_urgency(None))

    def test_backup(self):
        from database.snapshot import snapshot
        from database.sqlite import init_schema
        from config import settings
        import sqlite3
        from contextlib import closing
        old=settings.database_path
        legacy=root/'legacy.db'
        snapshot(old,legacy)
        def rows(path):
            with closing(sqlite3.connect(path)) as db:
                self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())
                return [db.execute('SELECT * FROM '+name+' ORDER BY id').fetchall() for name in ('users','tasks','subtasks')]
        with closing(sqlite3.connect(legacy)) as db:
            db.executescript('DROP TABLE receipts; DROP TABLE legacy_sources; DROP TABLE actent_migrations;')
        before=rows(legacy)
        try:
            settings.database_path=str(legacy)
            init_schema()
            init_schema()
        finally:
            settings.database_path=old
        backup,=root.glob('legacy.db.before-actent-*')
        restored=root/'restored.db'
        snapshot(backup,restored)
        self.assertEqual(before,rows(legacy))
        self.assertEqual(before,rows(restored))
        with self.assertRaises(FileExistsError): snapshot(backup,restored)

    def test_login_and_restart(self):
        from config import settings
        from main import create_app
        login=self.c.post('/api/auth/login',json={'email':self.__class__.__name__+'alice@example.org','password':'test-fixture'})
        self.assertEqual(login.status_code,200)
        settings.jwt_secret=''
        with TestClient(create_app()) as restarted:
            self.assertEqual(restarted.get('/api/auth/me',headers={'Authorization':'Bearer '+login.json()['token']}).status_code,200)
            self.assertEqual(restarted.get('/backend/config.py').status_code,404)
            self.assertEqual(restarted.get('/data/ceqt.db').status_code,404)
            self.assertEqual(restarted.get('/api/health').status_code,200)

    def test_legacy_time(self):
        with get_connection() as db:
            db.execute('UPDATE tasks SET deadline=? WHERE id=?',('2021-01-01T10:00',self.task['id']))
        db.close()
        self.assertEqual(self.c.post('/api/tasks/refresh').status_code,200)
        self.assertEqual(self.c.get(self.url).json()['deadline'],'2021-01-01T10:00')

    def test_migrated_task_revision(self):
        body = [dict(id='v', title='版本测试', urgency=0)]
        self.c.post('/api/tasks/migrate?workspace=revision', json=body)
        task = next(t for t in self.c.get(self.tasks).json() if t['title']=='版本测试')
        self.assertEqual(task['details']['manual_urgency'], 0)
        self.c.post(self.tasks+'/'+task['id']+'/complete')
        response = self.c.patch('/api/v1/tasks/'+task['id'],json={'version':1,'title':'stale'})
        self.assertEqual(response.status_code,409)

    def test_private_cache_and_auto_fallback(self):
        self.assertIn('no-store',self.c.get(self.tasks).headers.get('cache-control',''))
        updated = self.c.put(self.url,json={'urgency_mode':'auto','urgency':3}).json()
        self.assertEqual(updated['details']['manual_urgency'],3)
        self.assertEqual(self.c.put(self.url,json={'deadline':None}).json()['urgency'],3)

    def test_registration_race(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from unittest.mock import patch
        gate = Barrier(2)
        def hashed(_):
            gate.wait(timeout=5)
            return 'fixture'
        def register(_):
            return self.c.post('/api/auth/register',json=dict(email='race@example.org',password='fixture')).status_code
        with patch('routers.auth._hash_password',side_effect=hashed), ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(register,range(2))),[200,409])
