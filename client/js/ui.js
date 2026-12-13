/* Общие элементы интерфейса: меню, сообщения, форматирование */
const $ = (s) => document.querySelector(s);
const fmt = (iso) => new Date(iso).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' });
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/** Рисует меню; для гостя — «Войти», для пользователя — «Кабинет», для админа — «Админ-панель» */
async function renderNav(active) {
    let links = [['index.html', 'Главная'], ['doctors.html', 'Врачи']];
    if (Auth.isLoggedIn()) {
        links.push(['cabinet.html', 'Личный кабинет']);
        if (localStorage.getItem('is_staff') === 'true') links.push(['admin.html', 'Админ-панель']);
    } else links.push(['login.html', 'Вход / регистрация']);
    $('header').innerHTML = `<nav><span class="logo">Клиника «Здоровье»</span>` +
        links.map(([h, t]) => `<a href="${h}" class="${h === active ? 'active' : ''}">${t}</a>`).join('') +
        (Auth.isLoggedIn() ? `<a href="#" onclick="Auth.logout()">Выйти</a>` : '') + `</nav>`;
}

function showMsg(text, isError = false) {
    const el = $('#msg'); if (!el) return alert(text);
    el.textContent = text; el.className = 'msg' + (isError ? ' error' : ''); el.style.display = 'block';
    setTimeout(() => (el.style.display = 'none'), 5000);
}

/** Кнопки пагинации для ответа DRF {count, next, previous, results} */
function pager(data, page, onPage) {
    window._onPage = onPage;
    const pages = Math.max(1, Math.ceil(data.count / 10));
    return `<div class="pager"><button class="ghost" ${data.previous ? '' : 'disabled'} onclick="_onPage(${page - 1})">←</button>
        <span class="muted">Страница ${page} из ${pages} (всего ${data.count})</span>
        <button class="ghost" ${data.next ? '' : 'disabled'} onclick="_onPage(${page + 1})">→</button></div>`;
}
