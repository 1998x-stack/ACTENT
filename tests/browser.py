"""Run against a disposable local ACTENT instance."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import uuid
import os
import axe_playwright_python

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    page=browser.new_page(timezone_id='Asia/Shanghai', reduced_motion='reduce')
    page.set_default_timeout(4000)
    page.add_init_script(path=Path(axe_playwright_python.__file__).parent/'axe.min.js')
    errors=[]
    violations=[]
    def scan(name):
        found = page.evaluate('''async()=> (await axe.run(document,{runOnly:["wcag2a","wcag2aa","wcag21a","wcag21aa"]})).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])''')
        print('axe',name,found,flush=True)
        violations.extend(found)
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.route('https://**',lambda r:r.abort())
    page.on('dialog',lambda d:d.accept())
    page.goto('http://127.0.0.1:'+os.environ['ACTENT_TEST_PORT']+'/')
    page.wait_for_load_state('networkidle')
    def until(expression):
        for attempt in range(100):
            if page.evaluate(expression): return
            page.wait_for_timeout(40)
        raise AssertionError(expression)
    def shot(name):
        scan(name)
        page.screenshot(path='docs/evidence/'+name+'.png', full_page=True)
    shot('entry')
    page.click('[data-tab=register]')
    page.fill('#registerEmail',uuid.uuid4().hex+'@example.org')
    page.fill('#registerPassword','fixture-pass')
    page.click('#registerBtn')
    page.wait_for_selector('#newTask')
    assert page.evaluate("""()=>{
      for (const [w,h] of [[320,320],[1024,768],[1300,700]]) {
        for(let i=1;i<=7;i++) for(let u=0;u<=12;u++) {
          let {x,y}=CEQT.coordToPos(u,i,w,h), a=CEQT.posToCoord(x,y,w,h);
          if(x<0||y<0||x>=w||y>=h||a.urgency!==u||a.importance!==i)return false;
        }
      }
      return CEQT.posToCoord(0,0,0,0)===null;
    }"""
    )
    page.click('#newTask')
    page.fill('#taskTitle','制定研究计划 <示例>')
    page.select_option('#urgencySelect','0')
    page.fill('#deadlineInput','2030-01-01T09:00')
    page.fill('#subtaskInput','整理资料')
    page.click('#subtaskAddBtn')
    page.context.set_offline(True)
    page.click('#taskSaveBtn')
    page.wait_for_selector('#saveError:not(:empty)')
    assert page.input_value('#taskTitle').startswith('制定')
    page.context.set_offline(False)
    page.click('#taskSaveBtn')
    page.wait_for_selector('#taskModal',state='hidden')
    page.reload()
    page.click('[data-view=matrix]')
    page.wait_for_selector('.task-dot')
    assert page.evaluate('CEQT.state.tasks[0].urgency===0 && CEQT.state.tasks.length===1')
    page.click('.task-dot')
    assert page.input_value('#deadlineInput')=='2030-01-01T09:00'
    assert page.input_value('#reminderTime')=='2030-01-01T08:30'
    page.click('#subtaskList input')
    page.click('#taskSaveBtn')
    page.wait_for_selector('#taskModal',state='hidden')
    page.press('.task-dot','ArrowRight')
    until('CEQT.state.tasks[0].urgency===1')
    page.click('#undo')
    until('CEQT.state.tasks[0].urgency===0')
    page.drag_and_drop('.task-dot','#matrix',target_position={'x':450,'y':90})
    until('CEQT.state.tasks[0].urgency>0')
    shot('matrix')
    page.click('#listToggle')
    page.click('td button[data-action=complete]')
    until('CEQT.state.tasks[0].completed')
    page.click('[data-filter=completed]')
    page.click('td button[data-action=complete]')
    until('!CEQT.state.tasks[0].completed')
    page.reload()
    page.wait_for_selector('#newTask')
    assert page.evaluate('CEQT.state.tasks[0].subtasks[0].done')
    page.click('[data-view=plan]')
    page.fill('#goal','准备季度分享')
    page.fill('#success','完成十分钟分享')
    page.fill('.step [data-key=title]','梳理研究笔记')
    page.fill('.step [data-key=estimated_minutes]','25')
    page.fill('.step [data-key=next_action]','选出三个值得分享的发现')
    page.fill('.step [data-key=cue]','早餐后')
    page.fill('.step [data-key=response]','打开笔记')
    page.click('#append')
    page.locator('.step [data-key=title]').last.fill('撰写提纲')
    page.locator('.step [data-key=estimated_minutes]').last.fill('20')
    page.locator('.step [data-key=depends_on]').last.fill('1')
    page.click('#preview')
    page.wait_for_selector('#choices input')
    shot('plan')
    page.locator('#choices input').first.uncheck()
    page.click('#apply')
    page.wait_for_selector('#planError:not(:empty)')
    assert '前置' in page.inner_text('#planError')
    page.locator('#choices input').first.check()
    page.click('#apply')
    page.fill('#capacity','60')
    page.press('#capacity','Tab')
    until("document.querySelector('#budget').textContent.includes('25 / 48')")
    assert '等待' in page.inner_text('#warnings')
    assert '早餐后' in page.inner_text('#recommendations')
    for w in [1440,1024,768,390,320]:
        page.set_viewport_size({'width':w,'height':900})
        page.wait_for_timeout(150)
        if w==390: page.click('#themeToggle')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
        if w in [1440,390,320]: shot('today-'+str(w))
    page.evaluate("document.documentElement.style.fontSize='200%'")
    shot('zoom')
    page.evaluate("document.documentElement.style.fontSize=''")
    page.reload()
    page.wait_for_selector('article')
    assert page.evaluate("document.documentElement.dataset.theme==='light'")
    page.click('#settings')
    with page.expect_download() as export:
        page.click('#export')
    import json
    payload=json.loads(export.value.path().read_text())
    assert len(payload['tasks'])==3 and len(payload['dependencies'])==1 and 'password' not in payload
    print('PASS plan closure, capacity, dependency, If–Then, viewport widths, theme reload, export')
    page.click('#closeSettings')
    page.set_viewport_size({'width':1280,'height':900})
    page.locator('article button').filter(has_text='开始').first.click()
    page.wait_for_selector('#pause')
    page.fill('#resumeNote','接着写第三点')
    page.click('#pause')
    until("document.querySelector('#pause').textContent==='继续'")
    page.reload()
    page.click('[data-view=focus]')
    page.wait_for_selector('#pause')
    assert page.input_value('#resumeNote')=='接着写第三点'
    page.click('#pause')
    until("document.querySelector('#pause').textContent==='暂停'")
    page.click('#session summary')
    page.select_option('#friction',label='太复杂')
    assert page.input_value('#suggestion')
    shot('focus')
    until("document.querySelector('#elapsed').textContent!=='00:00:00'")
    page.click('#finish')
    page.wait_for_selector('#effort')
    until("document.querySelector('#effort').textContent.includes('累计')")
    shot('reflect')
    page.click('[data-view=today]')
    until("document.querySelector('#recommendations').textContent.includes('撰写提纲')")
    page.click('[data-view=matrix]')
    page.click('#listToggle')
    page.click('[data-filter=all]')
    page.locator('tr').filter(has_text='制定研究计划').locator('button[data-action=delete]').click()
    until('CEQT.state.tasks.length===2')
    page.click('[data-view=today]')
    page.fill('#quick','快速记录')
    page.press('#quick','Enter')
    until('CEQT.state.tasks.length===3')
    page.click('[data-view=matrix]')
    page.click('[aria-label="查看此处的 2 项任务"]')
    assert page.locator('#clusterItems button').count()==2
    page.keyboard.press('Escape')
    source=browser.new_page()
    source.goto(Path('index.html').resolve().as_uri())
    source.evaluate("""()=>{
        localStorage.currentUser='alpha';
        localStorage.tasks_alpha=JSON.stringify([{id:'old-id',title:'导入任务',urgency:0}]);
        localStorage.tasks_beta=JSON.stringify([{id:'other',title:'另一工作区'}]);
    }""")
    source.reload()
    assert source.input_value('#workspace')=='alpha'
    with source.expect_download() as transfer:
        source.click('#download')
    assert source.evaluate('!!localStorage.tasks_alpha && !!localStorage.tasks_beta')
    page.click('#settings')
    page.set_input_files('#legacyFile',transfer.value.path())
    until("CEQT.state.tasks.some(t=>t.title==='导入任务')")
    assert not page.evaluate("CEQT.state.tasks.some(t=>t.title==='另一工作区')")
    print('PASS delete, quick capture, collision picker, currentUser export and scoped import')
    assert not errors,errors
    assert not violations,violations
    print('PASS Chrome CRUD, offline retry, time, subtask, keyboard, undo, drag, 273 projections')
    browser.close()
