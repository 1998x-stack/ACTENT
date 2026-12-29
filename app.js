// app.js — UI logic
// Loaded AFTER data.js. Depends on window.CEQT.

(function() {
  'use strict';

  const C = window.CEQT;

  // === Constants ===
  const URGENCY_LABELS = ['1年', '半年', '3个月', '1个月', '1周', '3天', '1天', '10小时', '4小时', '2小时', '1小时', '30分钟', '15分钟'];
  const IMPORTANCE_LABELS = ['1星', '2星', '3星', '4星', '5星', '6星', '7星'];
  const CATEGORY_NAMES = { work: '工作', personal: '个人', study: '学习', health: '健康', family: '家庭', other: '其他' };
  const CATEGORIES = ['work', 'personal', 'study', 'health', 'family', 'other'];
  const PRIORITY_COLORS = ['#6c8cff', '#5a7de8', '#4a6dd4', '#5ca0d4', '#d4a05c', '#e87d5a', '#ff6b6b'];

  // === DOM Refs ===
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => document.querySelectorAll(sel);

  const dom = {
    authModal: $('#authModal'),
    loginEmail: $('#loginEmail'),
    loginPassword: $('#loginPassword'),
    loginBtn: $('#loginBtn'),
    registerEmail: $('#registerEmail'),
    registerPassword: $('#registerPassword'),
    registerBtn: $('#registerBtn'),
    authTabs: $('#authTabs'),
    loginError: $('#loginError'),
    registerError: $('#registerError'),
    userBadge: $('#userBadge'),
    mainContainer: $('#mainContainer'),
    themeToggle: $('#themeToggle'),
    matrix: $('#matrix'),
    addButton: $('#addButton'),
    tooltip: $('#tooltip'),
    taskModal: $('#taskModal'),
    taskModalTitle: $('#taskModalTitle'),
    contextMenu: $('#contextMenu'),
    helpOverlay: $('#helpOverlay'),
    searchInput: $('#searchInput'),
    filterChips: $('#filterChips'),
    matrixView: $('#matrixView'),
    listView: $('#listView'),
    profileView: $('#profileView'),
    viewSwitcher: $('#viewSwitcher'),
    taskTableBody: $('#taskTableBody'),
    listEmpty: $('#listEmpty'),
    statsGrid: $('#statsGrid'),
    createdTimeline: $('#createdTimeline'),
    completedTimeline: $('#completedTimeline'),
    refreshBtn: $('#refreshBtn'),
    deadlineInput: $('#deadlineInput'),
    polishBtn: $('#polishBtn'),
  };

  let isDragging = false;

  let editingTaskId = null;
  let contextTaskId = null;
  let tempSubtasks = [];
  let categoryChart = null;

  // === Auth Init ===
  async function initAuth() {
    const hero = $('h1');
    const words = hero.textContent.split(' ');
    hero.replaceChildren();
    let step = 0;
    for (const word of words) {
      const group = document.createElement('span');
      group.setAttribute('aria-hidden','true');
      for (const char of word) {
        const letter = document.createElement('i');
        letter.textContent = char;
        letter.style.animationDelay = step++ * 32 + 'ms';
        group.append(letter);
      }
      hero.append(group,' ');
    }
    for (let i=0; i<64; i++) {
      const dot = document.createElement('i');
      dot.style.transform = 'rotate(' + i*137.5 + 'deg) translateX(' + (48+Math.sqrt(i)*13) + 'px)';
      $('#orbit').append(dot);
    }
    motionPreference();
    if (location.protocol === 'file:') {
      $('#transfer').hidden = false;
      $('#account').hidden = true;
      $('#workspace').value = C.legacyWorkspace();
      $('#download').onclick = () => {
        try { download(C.readWorkspace($('#workspace').value)); }
        catch (e) { alert(e.message); }
      };
      return;
    }
    const authed = await C.checkAuth().catch(e => {
      dom.loginError.textContent = e.message;
      dom.loginError.style.display = 'block';
      return false;
    });
    if (authed) {
      showApp();
      return;
    }
    dom.authModal.classList.add('open');
    setupAuthListeners();
  }

  function setupAuthListeners() {
    // Tab switching
    dom.authTabs.addEventListener('click', function(e) {
      const btn = e.target.closest('.view-btn');
      if (!btn) return;
      dom.authTabs.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('loginForm').style.display = btn.dataset.tab === 'login' ? 'block' : 'none';
      document.getElementById('registerForm').style.display = btn.dataset.tab === 'register' ? 'block' : 'none';
    });

    async function submit(handler) {
      if (dom.authModal.inert) return;
      dom.authModal.inert = true;
      try { await handler(); }
      finally { dom.authModal.inert = false; }
    }
    for (const [button,password,handler] of [[dom.loginBtn,dom.loginPassword,handleLogin],
        [dom.registerBtn,dom.registerPassword,handleRegister]]) {
      button.addEventListener('click',()=>submit(handler));
      password.addEventListener('keydown', e=>{
        if (!e.isComposing && e.key==='Enter') submit(handler);
      });
    }
  }

  async function handleLogin() {
    const email = dom.loginEmail.value.trim();
    const pwd = dom.loginPassword.value;
    dom.loginError.style.display = 'none';
    if (!email || !pwd) { dom.loginError.textContent = '请填写邮箱和密码'; dom.loginError.style.display = 'block'; return; }
    try {
      await C.login(email, pwd);
      dom.authModal.classList.remove('open');
      showApp();
    } catch (e) {
      dom.loginError.textContent = '登录失败: ' + e.message;
      dom.loginError.style.display = 'block';
    }
  }

  async function handleRegister() {
    const email = dom.registerEmail.value.trim();
    const pwd = dom.registerPassword.value;
    dom.registerError.style.display = 'none';
    if (!email || !pwd) { dom.registerError.textContent = '请填写邮箱和密码'; dom.registerError.style.display = 'block'; return; }
    if (pwd.length < 6) { dom.registerError.textContent = '密码至少6位'; dom.registerError.style.display = 'block'; return; }
    try {
      await C.register(email, pwd);
      dom.authModal.classList.remove('open');
      showApp();
    } catch (e) {
      dom.registerError.textContent = '注册失败: ' + e.message;
      dom.registerError.style.display = 'block';
    }
  }

  function download(data) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(data)], {type:'application/json'}));
    a.download = 'ACTENT.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  function motionPreference() {
    const off = C.preference('noMotion');
    document.documentElement.classList.toggle('still', !!off);
    $('#motion').textContent = off ? '启用动效' : '关闭动效';
  }

  function showApp() {
    dom.authModal.classList.remove('open');
    $('.header').hidden = false;
    C.state.darkMode = C.preference('dark') ?? true;
    motionPreference();
    $('#motion').onclick = () => {
      C.preference('noMotion', !C.preference('noMotion'));
      motionPreference();
    };
    $('#newTask').onclick = () => openTaskModal(null,{importance:4,urgency:6});
    $('#import').onclick = () => $('#legacyFile').click();
    $('#legacyFile').onchange = async function() {
      try {
        const data = JSON.parse(await this.files[0].text());
        if (!data.workspace || !Array.isArray(data.tasks)) throw new Error('工作区格式错误');
        if (!confirm('将「' + data.workspace + '」的 ' + data.tasks.length + ' 项任务导入 ' + C.state.userEmail + '？原文件将保留。')) return;
        const result = await C.importWorkspace(data);
        alert('已导入 ' + result.migrated + ' 项。时间待确认 ' + result.ambiguous.length + ' 项。');
      } catch (e) { alert(e.message); }
      finally { this.value = ''; }
    };
    dom.mainContainer.style.display = 'block';
    dom.userBadge.textContent = (C.state.userEmail || '?').charAt(0).toUpperCase();
    dom.userBadge.setAttribute('aria-label',dom.userBadge.textContent+' 退出登录');
    C.applyTheme();
    updateThemeIcon();
    initMatrix();
    renderTasks();
    setupFocus();
    setupPlanning();
    setupEventListeners();
    updateViewVisibility();

    startReminderCheck();
  }

  dom.userBadge.addEventListener('click', function() {
    if (confirm('确定要退出登录吗？')) {
      C.logout();
    }
  });

  // === Theme Toggle ===
  function updateThemeIcon() {
    dom.themeToggle.textContent = C.state.darkMode ? '◐' : '◑';
  }

  dom.themeToggle.addEventListener('click', function() {
    C.toggleTheme();
    updateThemeIcon();
    renderTasks();
  });

  // === State Changed Listener ===
  window.addEventListener('state-changed', function() {
    updateThemeIcon();
    updateViewVisibility();
  });

  // === Matrix Rendering ===
  function initMatrix() {
    const m = dom.matrix;
    m.querySelectorAll('.grid-line, .label').forEach(el => el.remove());

    const cellWidthPct = 100 / 13;
    const cellHeightPct = 100 / 7;

    for (let i = 0; i <= 12; i++) {
      const line = document.createElement('div');
      line.className = 'grid-line vertical';
      line.style.left = `calc(50% + ${(i - 6) * cellWidthPct}%)`;
      m.appendChild(line);

      if (i < URGENCY_LABELS.length) {
        const label = document.createElement('div');
        label.className = 'label';
        label.textContent = URGENCY_LABELS[i];
        label.style.left = `calc(50% + ${(i - 6) * cellWidthPct}% - 20px)`;
        label.style.bottom = '6px';

        m.appendChild(label);
      }
    }

    for (let i = 0; i <= 6; i++) {
      const line = document.createElement('div');
      line.className = 'grid-line horizontal';
      line.style.top = `calc(50% + ${(3 - i) * cellHeightPct}%)`;
      m.appendChild(line);

      if (i < IMPORTANCE_LABELS.length) {
        const label = document.createElement('div');
        label.className = 'label';
        label.textContent = IMPORTANCE_LABELS[i];
        label.style.left = '8px';
        label.style.top = `calc(50% + ${(3 - i) * cellHeightPct}% - 8px)`;

        label.style.fontWeight = '700';
        m.appendChild(label);
      }
    }
  }

  function coordToPos(urgency, importance, w = dom.matrix.clientWidth, h = dom.matrix.clientHeight) {
    if (![urgency,importance,w,h].every(Number.isFinite) || w <= 0 || h <= 0) return null;
    return {x:(urgency+.5)*w/13, y:(7.5-importance)*h/7};
  }

  function posToCoord(x, y, w = dom.matrix.clientWidth, h = dom.matrix.clientHeight) {
    if (![x,y,w,h].every(Number.isFinite) || w <= 0 || h <= 0) return null;
    return {urgency:Math.max(0,Math.min(12,Math.floor(13*x/w))),
      importance:7-Math.max(0,Math.min(6,Math.floor(7*y/h)))};
  }
  Object.assign(C, {coordToPos,posToCoord});

  async function moveTask(task, coords) {
    if (!coords || task.urgency === coords.urgency && task.importance === coords.importance) return renderTasks();
    try {
      await C.updateTask(task.id, {...coords,urgency_mode:'manual'});
      $('#undo').hidden = false;
      $('#undo').onclick = async () => {
        try {
          await C.updateTask(task.id,{urgency:task.details?.manual_urgency??task.urgency,importance:task.importance,urgency_mode:task.details?.urgency_mode});
          $('#undo').hidden = true;
        } catch (e) { alert(e.message); }
      };
      document.querySelector('[data-task-id="'+CSS.escape(task.id)+'"]')?.focus();
    } catch (e) { renderTasks(); alert(e.message); }
  }

  function getTaskColor(importance, urgency) {
    const base = PRIORITY_COLORS[importance - 1];
    const opacity = Math.floor((0.4 + (urgency / 12) * 0.6) * 255).toString(16).padStart(2, '0');
    return base + opacity;
  }

  function getProgress(task) {
    if (!task.subtasks || task.subtasks.length === 0) return 0;
    const done = task.subtasks.filter(s => s.done).length;
    return done / task.subtasks.length;
  }

  function renderTasks() {
    const m = dom.matrix;
    dom.tooltip.classList.remove('visible');
    m.querySelectorAll('.task-dot').forEach(el => el.remove());

    if (!m.clientWidth) return;
    const cells = new Map();
    for (const task of C.getFilteredTasks()) {
      const key = task.urgency + '/' + task.importance;
      if (!cells.has(key)) cells.set(key,[]);
      cells.get(key).push(task);
    }
    cells.forEach(group => {
      const task = group[0];
      const dot = document.createElement('button');
      dot.setAttribute('aria-label', task.title + '，重要度' + task.importance + '，紧急度' + task.urgency + '，方向键移动');
      dot.className = 'task-dot';
      dot.dataset.taskId = task.id;
      const pos = coordToPos(task.urgency, task.importance);
      dot.style.left = (pos.x - 16) + 'px';
      dot.style.top = (pos.y - 16) + 'px';
      dot.style.backgroundColor = getTaskColor(task.importance, task.urgency);
      dot.style.boxShadow = `0 2px 12px ${getTaskColor(task.importance, task.urgency)}`;
      dot.textContent = task.title.charAt(0);

      if (group.length>1) {
        dot.textContent = group.length;
        dot.setAttribute('aria-label','查看此处的 '+group.length+' 项任务');
        dot.onclick = () => {
          $('#clusterItems').replaceChildren(...group.map(t=>actionButton(t.title,()=>{
            $('#cluster').close();
            openTaskModal(t.id);
          })));
          $('#cluster').showModal();
        };
        m.appendChild(dot);
        return;
      }
      const progress = getProgress(task);
      if (progress > 0) {
        const svgNS = 'http://www.w3.org/2000/svg';
        const svg = document.createElementNS(svgNS, 'svg');
        svg.setAttribute('class', 'progress-ring');
        svg.setAttribute('viewBox', '0 0 40 40');
        const circle = document.createElementNS(svgNS, 'circle');
        const r = 17, circ = 2 * Math.PI * r;
        circle.setAttribute('cx', '20');
        circle.setAttribute('cy', '20');
        circle.setAttribute('r', r.toString());
        circle.setAttribute('stroke-dasharray', circ.toString());
        circle.setAttribute('stroke-dashoffset', (circ * (1 - progress)).toString());
        svg.appendChild(circle);
        dot.appendChild(svg);
      }

      dot.addEventListener('mouseenter', function(e) {
        const info = `${task.title}\n重要: ${task.importance}星 | 紧急: ${URGENCY_LABELS[task.urgency]}\n分类: ${CATEGORY_NAMES[task.category] || '其他'}`;
        dom.tooltip.textContent = info;
        dom.tooltip.classList.add('visible');
        const rect = dot.getBoundingClientRect();
        const mRect = m.getBoundingClientRect();
        dom.tooltip.style.left = (rect.left - mRect.left + 16) + 'px';
        dom.tooltip.style.top = (rect.top - mRect.top - 8) + 'px';
      });

      dot.addEventListener('mouseleave', function() {
        dom.tooltip.classList.remove('visible');
      });

      dot.addEventListener('contextmenu', function(e) {
        e.preventDefault();
        contextTaskId = task.id;
        dom.contextMenu.classList.add('open');
        dom.contextMenu.style.left = e.pageX + 'px';
        dom.contextMenu.style.top = e.pageY + 'px';
      });

      dot.onkeydown = e => {
        if (!e.key.startsWith('Arrow')) return;
        e.preventDefault();
        const x = task.urgency + (e.key==='ArrowRight') - (e.key==='ArrowLeft');
        const y = task.importance + (e.key==='ArrowUp') - (e.key==='ArrowDown');
        moveTask(task, {urgency:Math.max(0,Math.min(12,x)),importance:Math.max(1,Math.min(7,y))});
      };
      let start;
      dot.onclick = e => { if (!e.detail || !isDragging && start) openTaskModal(task.id); };
      dot.onpointerdown = e => {
        if (e.button !== 0) return;
        start = e;
        dot.setPointerCapture(e.pointerId);
      };
      dot.onpointermove = e => {
        if (!start || !dot.hasPointerCapture(e.pointerId) || Math.hypot(e.clientX-start.clientX,e.clientY-start.clientY)<4) return;
        isDragging = true;
        const r = m.getBoundingClientRect();
        dot.style.left = e.clientX-r.left-16+'px';
        dot.style.top = e.clientY-r.top-16+'px';
      };
      dot.onpointercancel = () => { isDragging=false; start=null; renderTasks(); };
      dot.onpointerup = e => {
        if (!isDragging || !start) return;
        start = null;
        isDragging = false;
        const r = m.getBoundingClientRect();
        moveTask(task,posToCoord(e.clientX-r.left-m.clientLeft,e.clientY-r.top-m.clientTop));
      };

      m.appendChild(dot);
    });
  }

  dom.matrix.addEventListener('mousemove', function(e) {
    if (isDragging || e.target.closest(".task-dot")) { dom.addButton.classList.remove("visible"); return; }
    const rect = dom.matrix.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    const btn = dom.addButton;
    btn.style.left = (x - 20) + 'px';
    btn.style.top = (y - 20) + 'px';
    btn.classList.add('visible');
    btn.dataset.coordX = x;
    btn.dataset.coordY = y;
  });

  dom.matrix.addEventListener('mouseleave', function() {
    if (!isDragging) {
      dom.addButton.classList.remove('visible');
      dom.tooltip.classList.remove('visible');
    }
  });

  dom.addButton.addEventListener('click', function() {
    const x = parseFloat(dom.addButton.dataset.coordX);
    const y = parseFloat(dom.addButton.dataset.coordY);
    const coords = posToCoord(x-dom.matrix.clientLeft, y-dom.matrix.clientTop);
    openTaskModal(null, coords);
  });

  let draftKey, original, returnFocus;
  function localTime(instant) {
    if (!instant) return '';
    if (!/(Z|[+-]\d\d:\d\d)$/i.test(instant)) return '';
    const date = new Date(instant);
    if (!Number.isFinite(+date)) return '';
    return new Date(+date-date.getTimezoneOffset()*60000).toISOString().slice(0,16);
  }

  function readTime(data, name, value) {
    if (original && value === localTime(original[name])) return;
    if (!value) { data[name] = null; return; }
    const date = new Date(value);
    if (localTime(date.toISOString()) !== value) throw new Error('当地时间不存在');
    const later = new Date(+date + 3600000);
    if (localTime(later.toISOString()) === value && confirm('此时间重复出现，使用第二次？取消将使用第一次。')) {
      data[name] = later.toISOString();
    } else data[name] = date.toISOString();
  }

  function openTaskModal(taskId, coords) {
    const task = taskId ? C.state.tasks.find(t => t.id === taskId) : null;
    draftKey = crypto.randomUUID();
    original = task;
    $('#linkedGoal').textContent = task?.details?.goal_title || '';
    $('#minutes').value = task?.details?.estimated_minutes ?? '';
    $('#next').value = task?.details?.next_action || '';
    $('#criteria').value = task?.details?.acceptance_criteria || '';
    for (const key of planFields) $('#'+key).value = task?.details?.[key] || '';
    returnFocus = document.activeElement;
    $('#saveError').textContent = task && [task.deadline,task.reminderAt].some(v => v && !localTime(v))
      ? '原时间缺少时区，留空将保留原值。请重新指定时间。' : '';
    $('#subtaskInput').value = '';
    editingTaskId = taskId;
    tempSubtasks = task ? JSON.parse(JSON.stringify(task.subtasks || [])) : [];

    dom.taskModalTitle.textContent = task ? '编辑任务' : '添加新任务';
    $('#taskTitle').value = task ? task.title : '';
    $('#taskDesc').value = task ? (task.description || '') : '';
    $('#taskCategory').value = task ? task.category : 'other';
    $('#taskNotes').value = task ? (task.notes || '') : '';
    $('#importanceSlider').value = task ? task.importance : (coords ? coords.importance : 5);
    $('#mode').value = task?.details?.urgency_mode || (task?.deadline?'auto':'manual');
    $('#urgencySelect').value = task ? (task.details?.manual_urgency ?? task.urgency) : (coords ? coords.urgency : 8);
    $('#reminderTime').value = localTime(task?.reminderAt);
    $('#deadlineInput').value = localTime(task?.deadline);
    updateImportanceDisplay();
    updateUrgencyDisplay();
    renderSubtasksInModal();

    dom.mainContainer.inert = $('.header').inert = true;
    dom.taskModal.classList.add('open');
    $('#taskTitle').focus();
  }

  function closeTaskModal() {
    if (!dom.taskModal.classList.contains('open')) return;
    dom.mainContainer.inert = $('.header').inert = false;
    returnFocus?.focus();
    dom.taskModal.classList.remove('open');
    editingTaskId = null;
    tempSubtasks = [];
  }

  $('#taskCancelBtn').addEventListener('click', closeTaskModal);

  $('#taskSaveBtn').addEventListener('click', async function() {
    const title = $('#taskTitle').value.trim();
    if (!title) { alert('请输入任务标题'); return; }

    const data = {
      title: title,
      estimated_minutes:$('#minutes').value ? Number($('#minutes').value) : null,
      next_action:$('#next').value, acceptance_criteria:$('#criteria').value,
      ...Object.fromEntries(planFields.map(key=>[key,$('#'+key).value || null])),
      description: $('#taskDesc').value.trim(),
      category: $('#taskCategory').value,
      notes: $('#taskNotes').value.trim(),
      importance: parseInt($('#importanceSlider').value),
      urgency_mode:$('#mode').value,
      urgency: parseInt($('#urgencySelect').value),
      subtasks: tempSubtasks.map((s, i) => ({ ...s, order: i })),
    };
    this.disabled = $('#taskCancelBtn').disabled = true;
    try {
      if (!!data.cue !== !!data.response) throw new Error('请同时填写如果和那么');
      readTime(data, 'deadline', $('#deadlineInput').value);
      readTime(data, 'reminderAt', $('#reminderTime').value);
      if (data.reminderAt) requestNotificationPermission();
      if (editingTaskId) await C.updateTask(editingTaskId,data);
      else await C.addTask(data,draftKey);
      closeTaskModal();
    } catch (e) { $('#saveError').textContent = e.message; }
    finally { this.disabled = $('#taskCancelBtn').disabled = false; }
  });

  function updateImportanceDisplay() {
    const v = parseInt($('#importanceSlider').value);
    $('#importanceDisplay').textContent = v + '星';
    $('#importanceDisplay').style.color = PRIORITY_COLORS[v - 1];
  }

  function updateUrgencyDisplay() {
    const v = parseInt($('#urgencySelect').value);
    $('#urgencyDisplay').textContent = URGENCY_LABELS[v];
  }

  $('#importanceSlider').addEventListener('input', updateImportanceDisplay);
  $('#urgencySelect').addEventListener('change', updateUrgencyDisplay);

  $('#deadlineInput').addEventListener('change', function() {
    const dl = this.value;
    if (dl && !$('#reminderTime').value) {
      const reminderDate = new Date(new Date(dl).getTime() - 30 * 60000);
      const iso = localTime(reminderDate.toISOString());
      $('#reminderTime').value = iso;
    }
  });

  // === Subtask Management in Modal ===
  function renderSubtasksInModal() {
    const list = $('#subtaskList');
    list.innerHTML = '';
    tempSubtasks.forEach((s, i) => {
      const li = document.createElement('li');
      li.className = 'subtask-item';
      li.innerHTML = `
        <input type="checkbox" aria-label="完成第 ${i+1} 项子任务" ${s.done ? 'checked' : ''} data-idx="${i}">
        <span class="subtask-text ${s.done ? 'done' : ''}">${escapeHtml(s.text)}</span>
        <button class="btn btn-secondary" style="padding:2px 8px;font-size:11px;" data-idx="${i}" aria-label="删除第 ${i+1} 项子任务" data-action="remove">×</button>
      `;
      list.appendChild(li);
    });

    list.querySelectorAll('input[type="checkbox"]').forEach(cb => {
      cb.addEventListener('change', function() {
        const idx = parseInt(this.dataset.idx);
        tempSubtasks[idx].done = this.checked;
        renderSubtasksInModal();
      });
    });

    list.querySelectorAll('button[data-action="remove"]').forEach(btn => {
      btn.addEventListener('click', function() {
        const idx = parseInt(this.dataset.idx);
        tempSubtasks.splice(idx, 1);
        renderSubtasksInModal();
      });
    });
  }

  $('#subtaskAddBtn').addEventListener('click', function() {
    const text = $('#subtaskInput').value.trim();
    if (!text) return;
    tempSubtasks.push({ id: 'st_' + Date.now(), text: text, done: false, order: tempSubtasks.length });
    $('#subtaskInput').value = '';
    renderSubtasksInModal();
  });

  $('#subtaskInput').addEventListener('keydown', function(e) {
    if (!e.isComposing && e.key === 'Enter') {
      e.preventDefault();
      $('#subtaskAddBtn').click();
    }
  });

  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  // === Context Menu ===
  dom.contextMenu.querySelector('[data-action="edit"]').addEventListener('click', function() {
    dom.contextMenu.classList.remove('open');
    if (contextTaskId) openTaskModal(contextTaskId);
  });

  dom.contextMenu.querySelector('[data-action="complete"]').addEventListener('click', function() {
    dom.contextMenu.classList.remove('open');
    if (contextTaskId) {
      C.completeTask(contextTaskId).catch(e=>alert(e.message));
      renderTasks();
      renderListView();
    }
  });

  dom.contextMenu.querySelector('[data-action="delete"]').addEventListener('click', function() {
    dom.contextMenu.classList.remove('open');
    if (contextTaskId && confirm('确定要删除这个任务吗？')) {
      C.deleteTask(contextTaskId).catch(e=>alert(e.message));
      renderTasks();
      renderListView();
    }
  });

  document.addEventListener('click', function(e) {
    if (!dom.contextMenu.contains(e.target)) {
      dom.contextMenu.classList.remove('open');
    }
  });

  // === Keyboard Shortcuts ===
  function setupKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
      if (e.isComposing || document.querySelector('dialog[open]')) return;
      if (e.key === 'Escape') {
        if ($('#taskSaveBtn').disabled) return;
        if (isDragging) { isDragging=false; renderTasks(); }
        closeTaskModal();
        dom.contextMenu.classList.remove('open');
        dom.helpOverlay.classList.remove('open');
        return;
      }

      if (e.target.matches('input,textarea,select,[contenteditable]') || dom.taskModal.classList.contains('open')) return;
      if (e.ctrlKey && e.key === 'n') {
        e.preventDefault();
        const rect = dom.matrix.getBoundingClientRect();
        const coords = {urgency:6,importance:4};
        openTaskModal(null, coords);
        return;
      }

      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        C.setView('list');
        e.preventDefault();
        dom.searchInput.focus();
        return;
      }

      if (e.ctrlKey && e.key === 'f') {
        C.setView('list');
        e.preventDefault();
        const firstChip = dom.filterChips.querySelector('.filter-chip');
        if (firstChip) firstChip.focus();
        return;
      }

      if (e.key === '1' && !e.ctrlKey && !e.metaKey) {
        C.setView('matrix');
        updateViewVisibility();
        renderTasks();
        return;
      }
      if (e.key === '2' && !e.ctrlKey && !e.metaKey) {
        C.setView('list');
        updateViewVisibility();
        renderListView();
        return;
      }
      if (e.key === '3' && !e.ctrlKey && !e.metaKey) {
        C.setView('profile');
        updateViewVisibility();
        renderProfile();
        return;
      }

      if (e.key === '?' && !e.ctrlKey && !e.metaKey) {
        dom.helpOverlay.classList.toggle('open');
        return;
      }
    });

    $('#helpCloseBtn').addEventListener('click', function() {
      dom.helpOverlay.classList.remove('open');
    });
  }

  // === Search ===
  dom.searchInput.addEventListener('input', function() {
    C.setFilter('search', this.value);
    renderTasks();
    renderListView();
  });

  // === Filter Chips ===
  dom.filterChips.addEventListener('click', function(e) {
    const chip = e.target.closest('.filter-chip');
    if (!chip) return;

    const filter = chip.dataset.filter;

    dom.filterChips.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
    chip.classList.add('active');

    if (filter === 'all') {
      C.setFilter('category', null);
      C.setFilter('showCompleted', false);
    } else if (filter === 'completed') {
      C.setFilter('category', null);
      C.setFilter('showCompleted', true);
    } else {
      C.setFilter('category', filter);
      C.setFilter('showCompleted', false);
    }

    renderTasks();
    renderListView();
  });

  // === List View ===
  function renderListView() {
    const tbody = dom.taskTableBody;
    const tasks = C.getFilteredTasks();
    tbody.innerHTML = '';

    if (tasks.length === 0) {
      dom.listEmpty.style.display = 'block';
      return;
    }
    dom.listEmpty.style.display = 'none';

    tasks.forEach(task => {
      const tr = document.createElement('tr');
      tr.className = 'task-row' + (task.completed ? ' completed' : '');
      const statusIcon = task.completed ? '✅' : '○';
      tr.innerHTML = `
        <td>${statusIcon}</td>
        <td style="font-weight:600;cursor:pointer;" data-action="edit" data-id="${task.id}">${escapeHtml(task.title)}</td>
        <td>${CATEGORY_NAMES[task.category] || '其他'}</td>
        <td>${'⭐'.repeat(task.importance)}</td>
        <td>${URGENCY_LABELS[task.urgency]}</td>
        <td>
          <button class="btn btn-secondary" data-action="complete" data-id="${task.id}">${task.completed?'恢复':'完成'}</button>
          <button class="btn btn-secondary" data-action="edit" data-id="${task.id}">编辑</button>
          <button class="btn btn-danger" style="padding:4px 10px;font-size:12px;" data-action="delete" data-id="${task.id}">删除</button>
        </td>
      `;
      tbody.appendChild(tr);
    });

    tbody.querySelectorAll('[data-action="edit"]').forEach(el => {
      el.addEventListener('click', function() { openTaskModal(this.dataset.id); });
    });
    tbody.querySelectorAll('[data-action="complete"]').forEach(el => {
      el.addEventListener('click', function() {
        C.updateTask(this.dataset.id,{completed:!C.state.filters.showCompleted}).catch(e=>alert(e.message));
        renderTasks();
        renderListView();
      });
    });
    tbody.querySelectorAll('[data-action="delete"]').forEach(el => {
      el.addEventListener('click', function() {
        if (confirm('确定要删除这个任务吗？')) {
          C.deleteTask(this.dataset.id).catch(e=>alert(e.message));
          renderTasks();
          renderListView();
        }
      });
    });
  }

  // === View Switcher ===
  function updateViewVisibility() {
    const v = C.state.activeView;
    $('#focus').hidden = v !== 'focus';
    if (v==='focus') tickFocus();
    $('#listToggle').hidden = !['matrix','list'].includes(v);
    $('#listToggle').textContent = v==='matrix'?'列表':'矩阵';
    $('#listToggle').onclick = () => C.setView(v==='matrix'?'list':'matrix');
    $('#today').hidden = v !== 'today';
    $('#plan').hidden = v !== 'plan';
    $('.search-bar').hidden = dom.filterChips.hidden = !['matrix','list'].includes(v);
    if (v==='today' && !$('.header').hidden) renderToday();
    dom.matrixView.style.display = v === 'matrix' ? 'block' : 'none';
    dom.listView.classList.toggle('active', v === 'list');
    dom.profileView.classList.toggle('active', v === 'profile');

    dom.viewSwitcher.querySelectorAll('.view-btn').forEach(btn => {
      const current = btn.dataset.view === (v==='list'?'matrix':v);
      btn.classList.toggle('active',current);
      btn.setAttribute('aria-pressed',String(current));
    });

    if (v === 'list') renderListView();
    if (v === 'profile') renderProfile();
    if (v === 'matrix') renderTasks();
  }

  dom.viewSwitcher.addEventListener('click', function(e) {
    const btn = e.target.closest('.view-btn');
    if (!btn) return;
    C.setView(btn.dataset.view);
  });

  // === Reminder System ===
  let reminderInterval = null;

  function startReminderCheck() {
    if (reminderInterval) clearInterval(reminderInterval);

    reminderInterval = setInterval(checkReminders, 30000);
    document.addEventListener('visibilitychange', function() {
      if (!document.hidden) checkReminders();
    });
  }

  function checkReminders() {
    if (!('Notification' in window)) return;
    if (Notification.permission !== 'granted') return;

    const now = Date.now();
    C.state.tasks.forEach(task => {
      if (task.completed || !localTime(task.reminderAt)) return;
      const reminderTime = new Date(task.reminderAt).getTime();
      if (reminderTime <= now && reminderTime > now - 60000) {
        new Notification('任务提醒', {
          body: task.title + ' — ' + (task.description || ''),
          icon: 'favicon.ico',
          tag: task.id,
        });
      }
    });
  }

  function requestNotificationPermission() {
    if (!('Notification' in window)) return;
    if (Notification.permission === 'default') {
      Notification.requestPermission();
    }
  }

  // === Profile Page ===
  function renderProfile() {
    reflection();
    renderStats();
    renderCategoryChart();
    renderTimeline('created');
    renderTimeline('completed');
  }

  function renderStats() {
    const total = C.state.tasks.length;
    const completed = C.getCompletedTasks().length;
    const pending = total - completed;
    const rate = total > 0 ? Math.round((completed / total) * 100) : 0;

    dom.statsGrid.innerHTML = `
      <div class="stat-card"><div class="stat-label">总任务数</div><div class="stat-value">${total}</div></div>
      <div class="stat-card completed"><div class="stat-label">已完成</div><div class="stat-value">${completed}</div></div>
      <div class="stat-card pending"><div class="stat-label">进行中</div><div class="stat-value">${pending}</div></div>
      <div class="stat-card"><div class="stat-label">完成率</div><div class="stat-value">${rate}%</div></div>
    `;
  }

  function renderCategoryChart() {
    const ctx = document.getElementById('categoryChart');
    if (!ctx) return;
    if (!window.Chart) {
      if (!$('#charts')) {
        const script = document.createElement('script');
        script.id = 'charts';
        script.src = 'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.js';
        script.crossOrigin = 'anonymous';
        script.integrity = 'sha384-FcQlsUOd0TJjROrBxhJdUhXTUgNJQxTMcxZe6nHbaEfFL1zjQ+bq/uRoBQxb0KMo';
        script.onload = renderCategoryChart;
        document.head.append(script);
      }
      ctx.hidden = true;
      ctx.parentElement.querySelector('.section-title').textContent = '任务分类分布 · ' + CATEGORIES.map(c => CATEGORY_NAMES[c] + ' ' + C.state.tasks.filter(t=>t.category===c).length).join(' / ');
      return;
    }
    ctx.hidden = false;
    ctx.parentElement.querySelector('.section-title').textContent = '任务分类分布';
    const ctx2d = ctx.getContext('2d');

    if (categoryChart) categoryChart.destroy();

    const counts = {};
    CATEGORIES.forEach(cat => { counts[cat] = 0; });
    C.state.tasks.forEach(t => { if (counts[t.category] !== undefined) counts[t.category]++; });

    const chartColors = ['#ff6b6b', '#4ecdc4', '#ffd166', '#6c8cff', '#ffb74d', '#8888a0'];

    categoryChart = new Chart(ctx2d, {
      type: 'pie',
      data: {
        labels: CATEGORIES.map(c => CATEGORY_NAMES[c]),
        datasets: [{
          data: CATEGORIES.map(c => counts[c]),
          backgroundColor: chartColors,
          borderColor: getComputedStyle(document.documentElement).getPropertyValue('--bg-secondary').trim(),
          borderWidth: 2,
        }],
      },
      options: {
        animation:false,
        responsive:true,
        plugins: {
          legend: {
            position: 'right',
            labels: { color: getComputedStyle(document.documentElement).getPropertyValue('--text-primary').trim(), padding: 15, font: { size: 12 } },
          },
          title: { display: false },
        },
      },
    });
  }

  function renderTimeline(type) {
    const container = type === 'created' ? dom.createdTimeline : dom.completedTimeline;
    const tasks = (type === 'created'
      ? C.state.tasks.slice().sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt))
      : C.getCompletedTasks().sort((a, b) => new Date(b.completedAt) - new Date(a.completedAt))
    );

    if (tasks.length === 0) {
      container.innerHTML = '<div class="empty-state"><div class="empty-text">' + (type === 'created' ? '暂无创建的任务' : '暂无完成的任务') + '</div></div>';
      return;
    }

    const dateField = type === 'created' ? 'createdAt' : 'completedAt';
    container.innerHTML = tasks.map(task => {
      const color = getTaskColor(task.importance, task.urgency);
      return `
        <div class="timeline-item">
          <div class="timeline-badge" style="background:${color}">${task.title.charAt(0)}</div>
          <div class="timeline-date">${formatDate(task[dateField])}</div>
          <div class="timeline-content">
            <div class="timeline-title">${escapeHtml(task.title)}</div>
            <div class="timeline-tags">
              <span class="tag">${CATEGORY_NAMES[task.category]}</span>
              <span class="tag">${task.importance}星</span>
              <span class="tag">${URGENCY_LABELS[task.urgency]}</span>
              ${task.completed ? '<span class="tag done-tag">已完成</span>' : '<span class="tag pending-tag">进行中</span>'}
            </div>
          </div>
        </div>
      `;
    }).join('');
  }

  function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffDays = Math.floor(diffMs / 86400000);
    if (diffDays === 0) return '今天 ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    if (diffDays === 1) return '昨天';
    if (diffDays <= 7) return diffDays + '天前';
    return date.toLocaleDateString('zh-CN');
  }

  // === Resize Handler ===
  let resizeTimeout;
  window.addEventListener('resize', function() {
    clearTimeout(resizeTimeout);
    resizeTimeout = setTimeout(function() {
      initMatrix();
      renderTasks();
      if (categoryChart) categoryChart.resize();
    }, 100);
  });

  // === Setup ===
  function setupEventListeners() {
    setupKeyboardShortcuts();

    dom.refreshBtn.addEventListener('click', async function() {
      dom.refreshBtn.style.transform = 'rotate(360deg)';
      dom.refreshBtn.style.transition = 'transform 0.6s ease';
      try {
        await C.refreshTasks();
        renderTasks();
      } catch (e) { alert(e.message); }
      dom.refreshBtn.style.transform = 'rotate(0deg)';
      dom.refreshBtn.style.transition = 'none';
    });

    if (dom.polishBtn) {
      dom.polishBtn.addEventListener('click', async function() {
        const title = $('#taskTitle').value.trim();
        if (!title) { alert('请先输入任务标题'); return; }
        dom.polishBtn.textContent = '⏳ 分析中...';
        dom.polishBtn.disabled = true;
        try {
          if (!confirm('将标题、描述和分类发送给 DeepSeek 获取建议？')) return;
          const key = draftKey;
          const result = await C.apiFetch('/api/polish', {
            method:'POST', body:JSON.stringify({task_title:title,task_description:$('#taskDesc').value.trim(),category:$('#taskCategory').value})
          });
          if (key !== draftKey || !dom.taskModal.classList.contains('open')) return;
          const suggestions = result.subtasks.map(s => s.text);
          if (suggestions.length && confirm('追加以下子任务？\n' + suggestions.join('\n'))) {
            tempSubtasks.push(...suggestions.map(text => ({text,done:false})));
            renderSubtasksInModal();
          }
        } catch (e) { alert('润色失败: ' + e.message); }
        finally { dom.polishBtn.textContent = '✨ 润色'; dom.polishBtn.disabled = false; }
      });
    }
  }

  let focus = null, focusSince = 0;
  function tickFocus() {
    if (!focus || $('#focus').hidden) return;
    const seconds = focus.elapsed_seconds + (focus.status==='active' ? Math.floor((performance.now()-focusSince)/1000) : 0);
    $('#elapsed').textContent = [Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60]
      .map(n=>String(n).padStart(2,'0')).join(':');
  }

  function displayFocus(session) {
    focus = session;
    focusSince = performance.now();
    $('#session').hidden = !focus;
    $('#noSession').hidden = !!focus;
    if (!focus) return;
    const task = C.state.tasks.find(t=>t.id===focus.task_id);
    $('#focusTitle').textContent = task?.title || '当前行动';
    $('#focusNext').textContent = task?.details?.next_action || '';
    $('#focusCriteria').textContent = task?.details?.acceptance_criteria || '';
    $('#resumeNote').value = session.note;
    $('#pause').textContent = session.status==='active'?'暂停':'继续';
    tickFocus();
  }

  let focusKey, pendingBody, focusRead, focusBusy = false;
  async function changeFocus(task, status) {
    if (focusBusy) return;
    focusBusy = true;
    await focusRead;
    if (task && focus) {
      focusBusy = false;
      C.setView('focus');
      return;
    }
    const path = '/api/v1/focus/sessions' + (task?'':'/'+focus.id+'/transition');
    const body = JSON.stringify(task?{task_id:task.id}:{status,note:$('#resumeNote').value});
    if (pendingBody!==path+body) focusKey = crypto.randomUUID();
    pendingBody = path+body;
    $('#focusError').textContent = '';
    $('#session').inert = true;
    try {
      const session = await C.apiFetch(path,{method:'POST',body,headers:{'Idempotency-Key':focusKey}});
      pendingBody = null;
      displayFocus(session.ended_at?null:session);
      C.setView('focus');
      if (session.ended_at) {
        await C.loadTasks();
        C.setView(status==='completed'?'profile':'today');
      }
    } catch (e) {
      if (task) alert(e.message);
      else $('#focusError').textContent = e.message;
    } finally { focusBusy=false; $('#session').inert=false; }
  }

  function setupFocus() {
    focusRead = C.apiFetch('/api/v1/focus/sessions/current').then(displayFocus).catch(e=>$('#focusError').textContent=e.message);
    setInterval(tickFocus,1000);
    $('#pause').onclick=()=>changeFocus(null,focus.status==='active'?'paused':'active');
    $('#finish').onclick=()=>changeFocus(null,'completed');
    $('#cancelSession').onclick=()=>{if(confirm('结束专注并保留未完成的任务？')) changeFocus(null,'cancelled');};
    $('#friction').onchange = function() {
      $('#suggestion').value = ['', '先写一句可以验收的结果。','只做最小的一步，五分钟后再决定。','先写一份不必提交的草稿。',
        '可以先暂停，记下回来时的第一步。','记下缺少的材料或等待的回复。'][this.selectedIndex];
    };
  }

  async function reflection() {
    const summary = $('#effort');
    summary.textContent = '正在读取专注记录…';
    try {
      const {seconds,calibration} = await C.apiFetch('/api/v1/reflection/summary');
      summary.textContent = seconds ? '已完成专注累计 '+Math.floor(seconds/60)+' 分 '+seconds%60+' 秒' : '暂无已完成的专注时长';
      for (const [category,info] of Object.entries(calibration)) {
        summary.append(element('p',(CATEGORY_NAMES[category]||'其他')+' · '+info.count+' 个完成样本，实际 / 预计中位数（限幅） '+info.factor.toFixed(2)+' 倍'));
      }
    } catch (e) { summary.textContent=e.message; }
  }

  // Today and reviewed planning use confirmed server data.
  const post = (path, data, key) => C.apiFetch('/api/v1/planning/' + path, {
    method:'POST', body:JSON.stringify(data), headers:key ? {'Idempotency-Key':key} : {}
  });
  const planFields = ['cue','response','obstacle','coping_plan','alternative'];
  let renderRequest = 0;
  let expanded = false;
  const ignored = new Set();
  function element(tag, text, className = '') {
    const node = document.createElement(tag);
    node.textContent = text;
    node.className = className;
    return node;
  }
  function actionButton(label, fn, primary = false) {
    const button = element('button',label,primary?'btn btn-primary':'btn btn-secondary');
    button.onclick = fn;
    return button;
  }

  async function renderToday() {
    const request = ++renderRequest;
    const results = $('#recommendations');
    const capacity = $('#capacity').value;
    const buffer = Number($('#buffer').value)/100;
    const params = new URLSearchParams({buffer});
    if (capacity !== '') params.set('available_minutes',capacity);
    results.textContent = '正在读取计划…';
    $('#warnings').replaceChildren();
    $('#budget').textContent = '';
    $('#load').hidden = true;
    try {
      const plan = await C.apiFetch('/api/v1/planning/recommendations?' + params);
      if (request !== renderRequest) return;
      const tasks = new Map(C.state.tasks.map(t=>[t.id,t]));
      const known = plan.capacity !== null;
      const used = plan.capacity-plan.remaining;
      $('#budget').textContent = known ? '已安排 ' + used + ' / ' + plan.capacity + ' 分钟' : '填写可用时间后，再安排今天的行动。';
      $('#load').hidden = !known;
      $('#load').value = used / (plan.capacity || 1);
      const selected = new Set(plan.selected);
      results.replaceChildren();
      const candidates = plan.ranked.filter(r=>tasks.has(r.id) && !ignored.has(r.id)
        && (known ? selected.has(r.id) : !plan.blocked[r.id] && r.minutes !== 0));
      if (!candidates.length) {
        results.append(element('p',plan.ranked.length ? '暂无合适行动。可修改时间或查看下方任务。' : '从一个小目标开始，例如「整理分享提纲」。','panel'));
        results.append(actionButton('拆解一个意图',()=>C.setView('plan')));
      }
      for (const r of candidates.slice(0,expanded?undefined:3)) {
        const t = tasks.get(r.id);
        const d = t.details || {};
        const card = element('article','','panel');
        const why = '重要度 ' + t.importance + '/7 · 紧急度 ' + t.urgency + '/12' +
          (r.slack===null?'':' · 截止余量 '+Math.floor(r.slack)+' 分钟');
        card.append(element('small',(d.goal_title ? d.goal_title+' · ' : '')+(known?'已安排':'候选') + '  /  ' + (r.minutes===null?'待估时':r.minutes+' 分钟')),
          element('h4',t.title),element('p',d.next_action || d.acceptance_criteria || '可编辑下一步和验收条件'),
          element('p',why,'reason'));
        if (d.cue && d.response) card.append(element('p','如果'+d.cue+'，那么'+d.response));
        const actions = element('div','','actions');
        actions.append(actionButton(focus?'返回专注':'开始',()=>focus?C.setView('focus'):changeFocus(t),true),
          actionButton('完成',()=>C.completeTask(t.id).catch(e=>alert(e.message))),actionButton('编辑',()=>openTaskModal(t.id)),actionButton('暂时隐藏',()=>{ignored.add(t.id);renderToday();}));
        card.append(actions);
        results.append(card);
      }
      if (candidates.length>3) results.append(actionButton(expanded?'收起':'全部行动',()=>{expanded=!expanded;renderToday();}));
      if (ignored.size) results.append(actionButton('恢复隐藏',()=>{ignored.clear();renderToday();}));
      for (const r of plan.ranked) {
        const task = tasks.get(r.id);
        if (!task) continue;
        const waiting = plan.blocked[r.id];
        const issue = waiting ? '等待 '+waiting.map(id=>tasks.get(id)?.title).join('、') :
          r.minutes===0?'请确认完成':r.minutes===null?'待估时':known && !selected.has(r.id)?'容量不足':'';
        const risk = plan.conflicts.includes(r.id) ? '截止冲突 · ' : '';
        if (issue || risk) $('#warnings').append(actionButton(risk+task.title+' · '+issue,()=>openTaskModal(task.id)));
      }
    } catch (e) {
      if (request === renderRequest) results.replaceChildren(element('p',e.message),actionButton('重试',renderToday));
    }
  }

  function appendStep(action = {}) {
    const index = $('#steps').children.length + 1;
    const row = element('div','','step');
    row.action = action;
    row.append(element('b',String(index)));
    for (const [key,label,value] of [['title','行动',action.title],['estimated_minutes','分钟',action.estimated_minutes],
      ['depends_on','前置编号',action.depends_on?.join(',')],['next_action','下一步',action.next_action],
      ['acceptance_criteria','验收条件',action.acceptance_criteria],['cue','如果',action.if_then?.cue],['response','那么',action.if_then?.response]]) {
      const input = document.createElement('input');
      input.dataset.key = key;
      input.placeholder = label;
      input.setAttribute('aria-label',index+' '+label);
      if (key==='estimated_minutes') {input.type='number';input.min=1;}
      input.value = value ?? '';
      row.append(input);
    }
    $('#steps').append(row);
  }

  function goalData() {
    const title = $('#goal').value.trim();
    if (!title) throw new Error('请填写意图');
    return {title,why:$('#why').value,success_criteria:$('#success').value};
  }

  function setupPlanning() {
    let day;
    function syncDay() {
      const now = new Date();
      if (day===now.toDateString()) return;
      day = now.toDateString();
      $('#date').textContent = now.toLocaleDateString('zh-CN',{month:'long',day:'numeric',weekday:'long'});
      $('#capacity').value = C.preference('capacity'+day) ?? '';
      ignored.clear();
      expanded = false;
      if (C.state.activeView==='today' && !dom.mainContainer.hidden) renderToday();
    }
    syncDay();
    setInterval(syncDay,60000);
    document.addEventListener('visibilitychange',()=>{ if (!document.hidden) syncDay(); });
    $('#identity').textContent = C.state.userEmail;
    $('#settings').onclick = () => $('#preferences').showModal();
    $('#closeSettings').onclick = () => $('#preferences').close();
    $('#clearHistory').onclick = async () => {
      if (!confirm('永久删除本账号已结束的专注记录和恢复笔记？任务、当前专注和服务器运维日志保留。')) return;
      try {
        const result = await C.apiFetch('/api/v1/me/focus-history?confirm=true',{method:'DELETE'});
        alert('已删除 '+result.deleted+' 条记录。');
        if (C.state.activeView==='profile') reflection();
      } catch (e) { alert(e.message); }
    };
    $('#export').onclick = async () => {
      try { download(await C.apiFetch('/api/v1/me/export')); } catch(e) { alert(e.message); }
    };
    for (const name of ['capacity','buffer']) {
      const field = $('#'+name);
      if (name==='buffer') field.value = C.preference(name) ?? field.value;
      field.onchange = () => {
        if (!field.reportValidity()) return;
        C.preference(name==='capacity' ? name+day : name,field.value);
        renderToday();
      };
    }
    let quickKey = crypto.randomUUID();
    $('#quick').onkeydown = e => { if (e.isComposing && e.key==='Enter') e.preventDefault(); };
    $('#quick').oninput = () => {quickKey=crypto.randomUUID();};
    $('#capture').onsubmit = async e => {
      e.preventDefault();
      const button = $('#capture button');
      const title = $('#quick').value.trim();
      if (!title || button.disabled) return;
      const key = quickKey;
      button.disabled = true;
      $('#captureError').textContent = '';
      try {
        await C.addTask({title,importance:4,urgency:6},key);
        if (key===quickKey) {$('#quick').value='';quickKey=crypto.randomUUID();}
      } catch(e) { $('#captureError').textContent = e.message; }
      finally { button.disabled = false; }
    };

    let proposal, suggestion={}, applyKey;
    appendStep();
    $('#append').onclick = () => appendStep();
    function bind(selector, run) {
      $(selector).onclick = async function() {
        $('#planError').textContent = '';
        this.disabled = true;
        try { await run(); }
        catch (e) { $('#planError').textContent = e.message; }
        finally { this.disabled = false; }
      };
    }
    bind('#generate', async () => {
      const goal = goalData();
      if (!confirm('将意图、动机与约束、成功标准和粒度发送给 DeepSeek？只生成建议。')) return;
      const data = await post('compile',{goal,granularity:$('#grain').value,consent:true});
      if (!confirm('用 '+data.actions.length+' 条建议替换当前未提交的草稿？已有任务不变。')) return;
      suggestion = data;
      $('#assumptions').textContent = [...data.assumptions,...data.questions,...data.alternatives].join(' · ');
      $('#steps').replaceChildren();
      const ids = new Map(data.actions.map((a,i)=>[a.local_id,String(i+1)]));
      data.actions.forEach(a=>appendStep({...a,depends_on:a.depends_on.map(id=>ids.get(id))}));
    });
    bind('#preview', async () => {
      const goal = goalData();
      const actions = [...$$('.step')].map((row,i) => {
        const values = Object.fromEntries([...row.querySelectorAll('input')].map(input=>[input.dataset.key,input.value.trim()]));
        const {cue,response,estimated_minutes,depends_on,...rest} = values;
        if (!!cue !== !!response) throw new Error('请同时填写如果与那么');
        return {...row.action,...rest,local_id:String(i+1),estimated_minutes:estimated_minutes?Number(estimated_minutes):null,
          depends_on:depends_on.split(/[,， ]+/).filter(Boolean),if_then:cue?{cue,response}:null};
      }).filter(a=>a.title);
      if (!actions.length) throw new Error('请先填写一项行动');
      proposal = await post('proposals',{...suggestion,goal,actions},crypto.randomUUID());
      applyKey = crypto.randomUUID();
      $('#goalSummary').textContent = goal.title+' · '+goal.success_criteria;
      $('#choices').replaceChildren();
      for (const a of proposal.payload.actions) {
        const label = element('label');
        const cb = document.createElement('input');
        cb.type='checkbox'; cb.checked=true; cb.value=a.local_id;
        label.append(cb,document.createTextNode([a.local_id+' · '+a.title,a.estimated_minutes?a.estimated_minutes+' 分钟':'待估时',
          a.depends_on.length?'依赖 '+a.depends_on.join('、'):'',a.next_action,a.acceptance_criteria,
          a.if_then?'如果'+a.if_then.cue+'，那么'+a.if_then.response:'',a.obstacle,a.coping_plan,a.alternative,
          '重要度 '+(a.importance??4)+' · 紧急度 '+(a.urgency??6)].filter(Boolean).join(' / ')));
        $('#choices').append(label);
      }
      $('#editor').hidden=true;
      $('#review').hidden=false;
    });
    bind('#reject',async()=>{
      try { await post('proposals/'+proposal.id+'/reject'); }
      catch (e) {
        if (e.status!==409) throw e;
        $('#planError').textContent = '原预览已失效或已处理。草稿已保留，请核对现有任务后再生成。';
        await C.loadTasks().catch(()=>{});
      }
      $('#editor').hidden=false;
      $('#review').hidden=true;
    });
    bind('#apply',async()=>{
      const accepted = [...$$('#choices input:checked')].map(cb=>cb.value);
      await post('proposals/'+proposal.id+'/apply',{accepted},applyKey);
      await C.loadTasks();
      $('#steps').replaceChildren();
      for (const id of ['goal','why','success']) $('#'+id).value='';
      suggestion={};
      $('#assumptions').textContent='';
      appendStep();
      $('#editor').hidden=false;
      $('#review').hidden=true;
      C.setView('today');
    });
  }


  // === Init ===
  initAuth();
})();
