// Админ-панель: пациенты, врачи, записи, объявления, альбом
if (localStorage.getItem('is_staff') !== 'true') {
    location.href = 'login.html';
}

let current = 'patients';
const sections = { patients, doctors, appointments, announcements, gallery };

// Переключение вкладок
document.querySelectorAll('#tabs button').forEach((btn) => {
    btn.onclick = () => {
        current = btn.dataset.t;
        sections[current]();
    };
});

// Показать контент и кнопки страниц
function show(html, data, page, reload) {
    $('#content').innerHTML = html;
    $('#pager').innerHTML = data ? pager(data, page, reload) : '';
}

// Выполнить действие и показать ошибку, если она есть (например 403)
async function run(action) {
    try {
        await action();
    } catch (err) {
        showMsg(err.message, true);
    }
}

// Карточки записей (для истории пациента, истории врача и списка всех записей)
function appointmentCards(list) {
    let html = '';
    for (const a of list) {
        html += `<div class="card item"><div><b>${esc(a.doctor_name)}</b> — ${fmt(a.scheduled_at)}
            <div>Пациент: ${esc(a.patient_name)}</div>
            <div class="muted">${esc(a.reason)} · оценка: ${a.rating ?? '—'}</div></div>
            <button class="danger" onclick="deleteAppointment(${a.id})">Удалить запись</button></div>`;
    }
    return html || '<p class="muted">Пусто</p>';
}

async function deleteAppointment(id) {
    if (confirm('Удалить запись пациента?')) {
        await run(() => api(`/appointments/${id}/`, { method: 'DELETE' }));
        sections[current]();
    }
}

async function deleteItem(resource, id) {
    if (confirm('Удалить?')) {
        await run(() => api(`/${resource}/${id}/`, { method: 'DELETE' }));
        sections[current]();
    }
}

// ---------- Пациенты и история посещений ----------
async function patients(page = 1) {
    const data = await api('/patients/?page=' + page);
    let html = '';
    for (const p of data.results) {
        html += `<div class="card item"><div><b>${esc(p.last_name)} ${esc(p.first_name)}</b>
            <span class="muted">${esc(p.username)}</span></div>
            <button class="ghost" onclick="showHistory('patient', ${p.id})">История посещений</button></div>`;
    }
    show(html, data, page, patients);
}

// История по пациенту (patient) или по врачу (doctor)
async function showHistory(field, id, page = 1) {
    const data = await api(`/appointments/?${field}=${id}&page=${page}`);
    const back = field === 'patient' ? 'patients' : 'doctors';
    show(`<button class="ghost" onclick="${back}()">← Назад</button><h2>История</h2>` + appointmentCards(data.results),
         data, page, (p) => showHistory(field, id, p));
}

// ---------- Врачи ----------
async function doctors(page = 1) {
    const data = await api('/doctors/?page=' + page);
    let html = `<form class="card" id="form"><div class="row"><input name="full_name" placeholder="ФИО" required>
        <input name="specialty" placeholder="Специальность" required></div>
        <input name="bio" placeholder="О враче"><button>Добавить врача</button></form>`;
    for (const d of data.results) {
        html += `<div class="card item"><div><b>${esc(d.full_name)}</b> <span class="muted">${esc(d.specialty)}</span></div>
            <div><button class="ghost" onclick="showHistory('doctor', ${d.id})">История приёма</button>
            <button class="ghost" onclick="editDoctor(${d.id})">Изменить специальность</button>
            <button class="danger" onclick="deleteItem('doctors', ${d.id})">Удалить</button></div></div>`;
    }
    show(html, data, page, doctors);
    $('#form').onsubmit = (e) => addItem(e, '/doctors/', doctors);
}

async function editDoctor(id) {
    const specialty = prompt('Новая специальность');
    if (specialty) {
        await run(() => api(`/doctors/${id}/`, { method: 'PATCH', body: { specialty } }));
        doctors();
    }
}

// Общая функция добавления (врач, объявление, фото)
async function addItem(e, url, reload) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.target));
    await run(() => api(url, { method: 'POST', body }));
    reload();
}

// ---------- Все записи ----------
async function appointments(page = 1) {
    const data = await api('/appointments/?page=' + page);
    show(appointmentCards(data.results), data, page, appointments);
}

// ---------- Доска объявлений ----------
async function announcements(page = 1) {
    const data = await api('/announcements/?page=' + page);
    let html = `<form class="card" id="form"><div class="row">
        <select name="kind"><option value="event">Событие</option><option value="promo">Акция</option></select>
        <input name="title" placeholder="Заголовок" required></div>
        <textarea name="text" rows="2" placeholder="Текст" required></textarea><button>Опубликовать</button></form>`;
    for (const a of data.results) {
        html += `<div class="card item"><div><span class="badge ${a.kind}">${a.kind === 'promo' ? 'Акция' : 'Событие'}</span>
            <b>${esc(a.title)}</b><div class="muted">${esc(a.text)}</div></div>
            <div><button class="ghost" onclick="editAnnouncement(${a.id})">Изменить текст</button>
            <button class="danger" onclick="deleteItem('announcements', ${a.id})">Удалить</button></div></div>`;
    }
    show(html, data, page, announcements);
    $('#form').onsubmit = (e) => addItem(e, '/announcements/', announcements);
}

async function editAnnouncement(id) {
    const text = prompt('Новый текст');
    if (text) {
        await run(() => api(`/announcements/${id}/`, { method: 'PATCH', body: { text } }));
        announcements();
    }
}

// ---------- Альбом клиники ----------
async function gallery(page = 1) {
    const data = await api('/gallery/?page=' + page);
    let html = `<form class="card" id="form"><div class="row"><input name="title" placeholder="Подпись" required>
        <input name="image_url" type="url" placeholder="Ссылка на фото" required></div><button>Добавить фото</button></form><div class="grid">`;
    for (const g of data.results) {
        html += `<div class="card"><img src="${esc(g.image_url)}" alt=""><div class="muted">${esc(g.title)}</div>
            <button class="danger" onclick="deleteItem('gallery', ${g.id})">Удалить</button></div>`;
    }
    show(html + '</div>', data, page, gallery);
    $('#form').onsubmit = (e) => addItem(e, '/gallery/', gallery);
}

patients().catch((e) => showMsg(e.message, true));
