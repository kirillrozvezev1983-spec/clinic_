/* Слой работы с API: единая функция запроса + хранение JWT-токенов */
const API_URL = 'http://127.0.0.1:8000/api/v1';

const Auth = {
    get access()  { return localStorage.getItem('access'); },
    get refresh() { return localStorage.getItem('refresh'); },
    save(tokens)  { localStorage.setItem('access', tokens.access); if (tokens.refresh) localStorage.setItem('refresh', tokens.refresh); },
    logout()      { localStorage.clear(); location.href = 'login.html'; },
    isLoggedIn()  { return !!localStorage.getItem('access'); },
};

/** Запрос к API. При 401 пробует обновить access-токен через refresh. */
async function api(path, { method = 'GET', body, retry = true } = {}) {
    const headers = { 'Content-Type': 'application/json' };
    if (Auth.access) headers.Authorization = 'Bearer ' + Auth.access;
    const res = await fetch(API_URL + path, { method, headers, body: body ? JSON.stringify(body) : undefined });

    if (res.status === 401 && retry && Auth.refresh) {
        const r = await fetch(API_URL + '/token/refresh/', { method: 'POST', headers: { 'Content-Type': 'application/json' },
                                                    body: JSON.stringify({ refresh: Auth.refresh }) });
        if (r.ok) { Auth.save(await r.json()); return api(path, { method, body, retry: false }); }
        Auth.logout();
    }
    if (res.status === 204) return null;
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(formatError(data));
    return data;
}

/** Превращает ответ с ошибками DRF в читаемую строку */
function formatError(data) {
    if (data.detail) return data.detail;
    return Object.entries(data).map(([k, v]) => `${k}: ${[].concat(v).join(' ')}`).join('; ') || 'Ошибка запроса';
}
