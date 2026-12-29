// data.js — API client + explicit legacy transfer
// Attaches to window.CEQT. Load BEFORE app.js.

(function() {
  'use strict';

  const API_BASE = '';
  let authToken = localStorage.getItem('ceqt_token');
  let userEmail = localStorage.getItem('ceqt_email') || '';

  // State (server-confirmed data only)
  const state = {
    tasks: [],
    darkMode: true,
    activeView: 'today',
    userEmail: userEmail,
    filters: {
      search: '',
      category: null,
      showCompleted: false,
    },
  };

  // === API Helpers ===
  async function apiFetch(path, options = {}) {
    let res;
    try {
      res = await fetch(API_BASE + path, {
        signal: AbortSignal.timeout(35000),
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...(authToken ? { Authorization: 'Bearer ' + authToken } : {}),
          ...options.headers,
        },
      });
    } catch {
      throw new Error('连接中断，未确认保存。请检查网络后重试。');
    }
    if (!res.ok) {
      if (res.status === 401 && !['/api/auth/login','/api/auth/register'].includes(path)) {
        logout();
        throw new Error('登录已过期，请重新登录');
      }
      const error = await res.json().catch(() => ({}));
      throw new Error(typeof error.detail === 'string' ? error.detail : '请检查输入内容');
    }
    return res.json();
  }

  function logout() {
    localStorage.removeItem('ceqt_token');
    localStorage.removeItem('ceqt_email');
    authToken = null;
    state.tasks = [];
    if (document.querySelector('#mainContainer').style.display === 'block') location.reload();
  }

  window.addEventListener('storage', e => {
    if ((e.key === 'ceqt_token' || !e.key) && authToken !== localStorage.getItem('ceqt_token')) location.reload();
  });

  function normalize(t) {
    return { ...t, createdAt:t.created_at, updatedAt:t.updated_at, reminderAt:t.reminder_at,
      completedAt:t.completed_at, subtasks:t.subtasks.map(s => ({...s, order:s.sort_order})) };
  }

  function payload(task) {
    const {reminderAt, subtasks, ...fields} = task;
    return JSON.stringify({...fields, reminder_at:reminderAt,
      subtasks:subtasks?.map(({id,text,done},sort_order) => ({id,text,done,sort_order}))});
  }

  function legacyWorkspace() {
    return localStorage.currentWorkspace || localStorage.currentUser || '';
  }

  function readWorkspace(workspace) {
    const tasks = JSON.parse(localStorage.getItem('tasks_' + workspace) || '[]');
    if (!Array.isArray(tasks) || !tasks.length) throw new Error('没有可导出的任务');
    return {workspace,tasks};
  }

  async function importWorkspace({workspace,tasks}) {
    const result = await apiFetch('/api/tasks/migrate?workspace=' + encodeURIComponent(workspace),
      {method:'POST', body:JSON.stringify(tasks)});
    await loadTasks();
    return result;
  }

  // === Auth ===
  async function login(email, password) {
    const res = await apiFetch('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    authToken = res.token;
    userEmail = res.user.email;
    state.userEmail = userEmail;
    localStorage.setItem('ceqt_token', authToken);
    localStorage.setItem('ceqt_email', userEmail);
    await loadTasks();
    return res;
  }

  async function register(email, password) {
    const res = await apiFetch('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    authToken = res.token;
    userEmail = res.user.email;
    state.userEmail = userEmail;
    localStorage.setItem('ceqt_token', authToken);
    localStorage.setItem('ceqt_email', userEmail);
    return res;
  }

  async function checkAuth() {
    if (!authToken) return false;
    const me = await apiFetch('/api/auth/me');
    state.userEmail = userEmail = me.email;
    await loadTasks();
    return true;
  }

  async function loadTasks() {
    state.tasks = (await apiFetch('/api/tasks')).map(normalize);
    dispatchChange();
  }

  async function addTask(data, key = crypto.randomUUID()) {
    const task = normalize(await apiFetch('/api/v1/tasks', {method:'POST', body:payload(data),
      headers:{'Idempotency-Key':key}}));
    if (!state.tasks.some(t => t.id === task.id)) state.tasks.push(task);
    dispatchChange();
    return task;
  }

  async function updateTask(id, updates) {
    const version = state.tasks.find(t=>t.id===id)?.details?.version ?? 1;
    const task = normalize(await apiFetch('/api/v1/tasks/' + id, {method:'PATCH', body:payload({version,...updates})}));
    const idx = state.tasks.findIndex(t => t.id === id);
    if (idx !== -1) state.tasks[idx] = task;
    dispatchChange();
    return task;
  }

  async function deleteTask(id) {
    await apiFetch(`/api/v1/tasks/${id}`, { method: 'DELETE' });
    state.tasks = state.tasks.filter(t => t.id !== id);
    dispatchChange();
  }

  async function completeTask(id) {
    return updateTask(id, {completed:true});
  }

  async function refreshTasks() {
    await apiFetch('/api/tasks/refresh', { method:'POST' });
    await loadTasks();
  }

  function preference(name, value) {
    const key = 'actent:' + userEmail + ':' + name;
    if (value !== undefined) localStorage.setItem(key, JSON.stringify(value));
    return JSON.parse(localStorage.getItem(key) || 'null');
  }

  // === Filters ===
  function getFilteredTasks() {
    return state.tasks.filter(t => {
      if (state.filters.search) {
        const q = state.filters.search.toLowerCase();
        if (!t.title.toLowerCase().includes(q) && !(t.description||'').toLowerCase().includes(q) && !(t.notes||'').toLowerCase().includes(q)) return false;
      }
      if (state.filters.category && t.category !== state.filters.category) return false;
      if (state.filters.showCompleted !== t.completed) return false;
      return true;
    });
  }

  function getActiveTasks() { return state.tasks.filter(t => !t.completed); }
  function getCompletedTasks() { return state.tasks.filter(t => t.completed); }

  function setView(view) { state.activeView = view; dispatchChange(); }
  function setFilter(key, value) { state.filters[key] = value; dispatchChange(); }

  function applyTheme() { document.documentElement.setAttribute('data-theme', state.darkMode ? 'dark' : 'light'); }
  function toggleTheme() { state.darkMode = !state.darkMode; preference("dark", state.darkMode); applyTheme(); dispatchChange(); }

  function dispatchChange() { window.dispatchEvent(new CustomEvent('state-changed', { detail: state })); }

  window.CEQT = {
    apiFetch, logout, preference, legacyWorkspace, readWorkspace, importWorkspace,
    state, login, register, checkAuth, loadTasks,
    addTask, updateTask, deleteTask, completeTask, refreshTasks,
    toggleTheme, setView, setFilter,
    getFilteredTasks, getActiveTasks, getCompletedTasks, applyTheme,
  };
})();
