importScripts('common.js');

chrome.action.onClicked.addListener(() => chrome.runtime.openOptionsPage());

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === 'speak') {
    if (!msg.enqueue) chrome.tts.stop();
    chrome.tts.speak(msg.text, { lang: 'zh-TW', rate: msg.rate || 1.0, enqueue: !!msg.enqueue });
  } else if (msg.type === 'openOptions') {
    chrome.runtime.openOptionsPage();
  } else if (msg.type === 'checkUpdate') {
    checkUpdate(!!msg.force).then(sendResponse, (e) => sendResponse({ ok: false, error: String(e.message || e) }));
    return true;
  } else if (msg.type === 'openDownload') {
    chrome.tabs.create({ url: DOWNLOAD_URL });
  } else if (msg.type === 'syncIfStale') {
    syncIfStale().then(sendResponse, (e) => sendResponse({ ok: false, error: String(e.message || e) }));
    return true;
  }
});

// 開啟借還書頁面時，若名單超過設定時數沒更新，就從雲端抓一次
async function syncIfStale() {
  const { settings = {}, meta = {} } = await chrome.storage.local.get(['settings', 'meta']);
  const st = { ...DEFAULT_SETTINGS, ...settings };
  if (!st.cloudUrl || !st.cloudToken || !st.autoSyncHours) return { ok: true, skipped: true };
  const last = meta.syncedAt ? Date.parse(meta.syncedAt) : 0;
  if (Date.now() - last < st.autoSyncHours * 3600e3) return { ok: true, skipped: true };
  const { students, updatedAt } = await cloudDownload(st.cloudUrl, st.cloudToken);
  if (!students.length) return { ok: false, error: '雲端名單是空的' };
  await chrome.storage.local.set({
    students,
    meta: { ...meta, updatedAt, syncedAt: new Date().toISOString(), source: '雲端試算表' }
  });
  return { ok: true, count: students.length };
}

// 到 GitHub 看最新版號（每 12 小時最多一次；force＝立即）
async function checkUpdate(force) {
  const { updateInfo = {} } = await chrome.storage.local.get('updateInfo');
  if (!force && updateInfo.checkedAt && Date.now() - Date.parse(updateInfo.checkedAt) < 12 * 3600e3) return { ok: true, ...updateInfo, cached: true };
  const res = await fetch(LATEST_MANIFEST_URL + '?t=' + Date.now(), { cache: 'no-store' });
  if (!res.ok) throw new Error('GitHub 回應 ' + res.status);
  const latest = (await res.json()).version;
  const info = { latest, checkedAt: new Date().toISOString() };
  await chrome.storage.local.set({ updateInfo: info });
  return { ok: true, ...info };
}
