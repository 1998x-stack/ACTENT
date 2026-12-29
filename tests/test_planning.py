import test_app
import unittest


class Planning(unittest.TestCase):
    setUpClass = classmethod(test_app.Application.setUpClass.__func__)

    def setUp(self):
        self.c = self.client
        self.c.headers.update(self.alice)
        self.path = '/api/v1/planning/proposals'
        self.body = dict(goal=dict(title='发表研究'),actions=[
            dict(local_id='a',title='收集材料',estimated_minutes=30,urgency=0),
            dict(local_id='b',title='交付',estimated_minutes=15,depends_on=['a'])])

    def test_plan(self):
        count = len(self.c.get('/api/tasks').json())
        h={'Idempotency-Key':'preview'}
        preview=self.c.post(self.path,json=self.body,headers=h)
        self.assertEqual(preview.status_code,200)
        self.assertEqual(len(self.c.get('/api/tasks').json()),count)
        path=self.path+'/'+preview.json()['id']
        self.assertEqual(self.c.get(path,headers=self.bob).status_code,404)
        h={'Idempotency-Key':'apply'}
        self.assertEqual(self.c.post(path+'/apply',json={'accepted':['b']},headers=h).status_code,422)
        data={'accepted':['a','b']}
        r=self.c.post(path+'/apply',json=data,headers=h)
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(self.c.post(path+'/apply',json=data,headers=h).json(),r.json())
        self.assertEqual(self.c.post(path+'/apply',json=data,headers={'Idempotency-Key':'again'}).status_code,409)
        task,child=r.json()['task_ids']
        rec='/api/v1/planning/recommendations?available_minutes='
        plan=self.c.get(rec+'40').json()
        self.assertIn(task,plan['selected'])
        self.assertIn(child,plan['blocked'])
        self.assertFalse(self.c.get(rec+'20').json()['selected'])
        self.c.post('/api/tasks/'+task+'/complete')
        self.assertIn(child,self.c.get(rec+'20').json()['selected'])

    def test_cycle(self):
        self.body['actions'][0]['depends_on']=['b']
        self.assertEqual(self.c.post(self.path,json=self.body,headers={'Idempotency-Key':'cycle'}).status_code,422)

    def test_reject(self):
        r=self.c.post(self.path,json=self.body,headers={'Idempotency-Key':'cancel'})
        path=self.path+'/'+r.json()['id']
        self.assertEqual(self.c.post(path+'/reject').status_code,200)
        self.assertEqual(self.c.post(path+'/apply',json={'accepted':['a']},headers={'Idempotency-Key':'late'}).status_code,409)

    def test_version_dependency(self):
        a,b=[self.c.post('/api/tasks',json={'title':x}).json()['id'] for x in ['甲','乙']]
        path='/api/v1/tasks/'
        data={'version':1,'estimated_minutes':5}
        self.assertEqual(self.c.patch(path+a,json=data).json()['details']['version'],2)
        self.assertEqual(self.c.patch(path+a,json=data).status_code,409)
        self.assertEqual(self.c.patch(path+a,json={}).headers['content-type'],'application/problem+json')
        self.assertEqual(self.c.put(path+a+'/dependencies',json={'prerequisite_ids':[b]}).status_code,200)
        self.assertEqual(self.c.put(path+b+'/dependencies',json={'prerequisite_ids':[a]}).status_code,422)
        foreign=self.c.post('/api/tasks',headers=self.bob,json={'title':'他人'}).json()['id']
        self.assertEqual(self.c.put(path+a+'/dependencies',json={'prerequisite_ids':[foreign]}).status_code,404)
        self.assertNotIn(foreign,str(self.c.get('/api/v1/me/export').json()))

    def test_provider(self):
        from unittest.mock import patch
        from config import settings
        from httpx import Response, Request
        import json
        path='/api/v1/planning/compile'
        body={'goal':self.body['goal'],'granularity':'适中','consent':True}
        self.assertEqual(self.c.post(path,json=body).status_code,503)
        with patch.object(settings,'deepseek_api_key','fixture'), patch.object(settings,'deepseek_default_model','fixture'), patch('httpx.AsyncClient.post') as send:
            for content, status in [('invalid',503),(json.dumps(self.body),200)]:
                send.return_value=Response(200,request=Request('POST','https://example.invalid'),
                    json={'choices':[{'message':{'content':content}}]})
                self.assertEqual(self.c.post(path,json=body).status_code,status)

    def test_focus(self):
        from unittest.mock import patch
        from datetime import datetime,timezone,timedelta
        baseline=self.c.get('/api/v1/reflection/summary').json()['seconds']
        tid=self.c.post('/api/tasks',json={'title':'专注'}).json()['id']
        path='/api/v1/focus/sessions'
        start=datetime.now(timezone.utc)
        with patch('routers.focus.clock',return_value=start) as clock:
            h={'Idempotency-Key':'first'}
            r=self.c.post(path,json={'task_id':tid},headers=h)
            self.assertEqual(r.status_code,200)
            sid=r.json()['id']
            self.assertEqual(self.c.post(path,json={'task_id':tid},headers=h).json()['id'],sid)
            self.assertEqual(self.c.post(path,json={'task_id':tid},headers={'Idempotency-Key':'second'}).status_code,409)
            url=path+'/'+sid+'/transition'
            self.assertEqual(self.c.post(url,json={'status':'paused'},headers={**self.bob,'Idempotency-Key':'x'}).status_code,404)
            for i,(seconds,status,elapsed) in enumerate([(60,'paused',60),(180,'active',60),(240,'paused',120),(300,'completed',120)]):
                clock.return_value=start+timedelta(seconds=seconds)
                r=self.c.post(url,json={'status':status},headers={'Idempotency-Key':str(i)})
                self.assertEqual(r.json()['elapsed_seconds'],elapsed)
            self.assertEqual(self.c.post(url,json={'status':'completed'},headers={'Idempotency-Key':'again'}).status_code,409)
        self.assertTrue(self.c.get('/api/tasks/'+tid).json()['completed'])
        self.assertEqual(self.c.get('/api/v1/reflection/summary').json()['seconds'],baseline+120)

    def test_partial(self):
        path=self.path+'/'+self.c.post(self.path,json=self.body,headers={'Idempotency-Key':'partial'}).json()['id']
        r=self.c.post(path+'/apply',json={'accepted':['a']},headers={'Idempotency-Key':'one'})
        self.assertEqual(len(r.json()['task_ids']),1)
        self.assertEqual(self.c.get(path).json()['accepted'],['a'])
        self.assertEqual(self.c.post(path+'/apply',json={'accepted':['a','b']},headers={'Idempotency-Key':'more'}).status_code,409)
        self.c.delete('/api/tasks/'+r.json()['task_ids'][0])

    def test_pagination(self):
        url='/api/v1/tasks'
        for i in range(3):
            self.assertEqual(self.c.post(url,json={'title':str(i)},headers={'Idempotency-Key':'page'+str(i)}).status_code,201)
        r=self.c.get(url,params={'limit':2}).json()
        params={'cursor':r['next_cursor'],'limit':2}
        page=self.c.get(url,params=params).json()
        self.assertTrue(set(t['id'] for t in page['items']).isdisjoint(t['id'] for t in r['items']))
        self.assertEqual(self.c.get(url,params=params,headers=self.bob).status_code,422)
        self.assertEqual(self.c.get(url,params=dict(params,completed=True)).status_code,422)
        self.assertEqual(self.c.get(url,params={'limit':201}).status_code,422)

    def test_calibration(self):
        from database.sqlite import get_connection
        from contextlib import closing
        for i in range(5):
            task=self.c.post('/api/tasks',json={'title':'测量','category':'study','estimated_minutes':10}).json()
            self.c.post('/api/tasks/'+task['id']+'/complete')
            with closing(get_connection()) as db:
                db.execute("""INSERT INTO focus_sessions(id,owner_id,task_id,status,started_at,ended_at)
                     VALUES(?,?,?,'completed','2026-01-01T01:00:00Z','2026-01-01T01:20:00Z')""",
                     (str(i),task['user_id'],task['id']))
                db.commit()
            stats=self.c.get('/api/v1/reflection/summary').json()['calibration']
            if i<4: self.assertNotIn('study',stats)
            else: self.assertEqual(stats['study'],{'count':5,'factor':2})

    def test_action_plan(self):
        task=self.c.post('/api/tasks',json={'title':'线索'}).json()['id']
        path='/api/v1/tasks/'+task+'/action-plan'
        body={'cue':'到办公室','response':'打开草稿','version':1}
        self.assertEqual(self.c.put(path,json=body,headers=self.bob).status_code,404)
        self.assertEqual(self.c.put(path,json=body).status_code,200)
        self.assertEqual(self.c.get(path).json()['cue'],body['cue'])
        self.assertEqual(self.c.put(path,json=body).status_code,409)
        self.assertEqual(self.c.delete(path,params={'version':2}).status_code,200)
        self.assertEqual(self.c.get(path).status_code,404)

    def test_clear_logs(self):
        path='/api/v1/me/focus-history'
        self.assertEqual(self.c.delete(path).status_code,422)
        self.assertEqual(self.c.delete(path,params={'confirm':True},headers=self.bob).json()['deleted'],0)

    def test_separate_urgency(self):
        task=self.c.post('/api/tasks',json={'title':'手动','urgency':0,'urgency_mode':'manual',
                         'deadline':'2020-01-01T12:00:00+08:00'}).json()
        path='/api/tasks/'+task['id']
        self.c.post('/api/tasks/refresh')
        result=self.c.get(path).json()
        self.assertEqual(result['urgency'],0)
        self.assertEqual(result['details']['computed_urgency'],12)
        result=self.c.put(path,json={'urgency_mode':'auto'}).json()
        self.assertEqual(result['urgency'],12)
        self.assertEqual(result['details']['manual_urgency'],0)
        result=self.c.put(path,json={'deadline':None}).json()
        self.assertIsNone(result['details']['computed_urgency'])
        self.assertEqual(result['urgency'],0)

    def test_history_removal(self):
        tid=self.c.post('/api/tasks',json={'title':'保留任务'}).json()['id']
        h={'Idempotency-Key':'clear-session'}
        path='/api/v1/focus/sessions'
        sid=self.c.post(path,headers=h,json={'task_id':tid}).json()['id']
        self.c.post(path+'/'+sid+'/transition',headers=h,json={'status':'cancelled','note':'删除此笔记'})
        self.assertEqual(self.c.delete('/api/v1/me/focus-history?confirm=true',headers=self.bob).json()['deleted'],0)
        self.assertGreaterEqual(self.c.delete('/api/v1/me/focus-history?confirm=true').json()['deleted'],1)
        self.assertNotIn('删除此笔记',self.c.get('/api/v1/me/export').text)
        self.assertEqual(self.c.get('/api/tasks/'+tid).status_code,200)
