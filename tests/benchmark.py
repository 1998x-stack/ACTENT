"""Local single-client API sample, including validation and serialization."""
import math
import platform
import sys
import time
from contextlib import closing
import test_app
from fastapi.testclient import TestClient

print(platform.platform(), platform.machine(), sys.version.split()[0])
with TestClient(test_app.app) as client:
    user=client.post('/api/auth/register',json={'email':'bench@example.org','password':'local-fixture'}).json()
    client.headers['Authorization']='Bearer '+user['token']
    with closing(test_app.get_connection()) as db:
        db.executemany("INSERT INTO tasks(id,user_id,title) VALUES(?,?,?)",
                       [(str(i),user['user']['id'],'性能样例'+str(i)) for i in range(1000)])
        db.executemany("INSERT INTO subtasks(id,task_id,text) VALUES(?,?,?)",
                       [(str(i),str(i),'子任务') for i in range(1000)])
        db.commit()
    for url in ['/api/tasks','/api/v1/tasks','/api/v1/planning/recommendations?available_minutes=120']:
        samples=[]
        for i in range(31):
            start=time.perf_counter()
            response=client.get(url)
            elapsed=(time.perf_counter()-start)*1000
            assert response.status_code==200
            if url=='/api/tasks': assert len(response.json())==1000
            if i: samples.append(elapsed)
        print(url,'n=30 warm, concurrency=1, nearest-rank p95 ms',round(sorted(samples)[math.ceil(.95*len(samples))-1],2))
