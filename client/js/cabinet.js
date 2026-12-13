// Личный кабинет пациента: профиль, запись на приём, история, оценка, отмена записи
if (!Auth.isLoggedIn()) {
    location.href = 'login.html';
}

async function loadProfile() {
    const me = await api('/me/');
    $('#profile').innerHTML = `<b>${esc(me.first_name)} ${esc(me.last_name)}</b> <span class="muted">(${esc(me.username)}) ${esc(me.email)}</span>`;
}

// Список врачей для выбора
async function loadDoctors() {
    const data = await api('/doctors/');
    let options = '<option value="">— выберите врача —</option>';
    for (const d of data.results) {
        options += `<option value="${d.id}">${esc(d.full_name)} — ${esc(d.specialty)}</option>`;
    }
    $('#doctor').innerHTML = options;
}

// Запись на приём
$('#book-form').onsubmit = async (e) => {
    e.preventDefault();
    const body = {
        doctor: $('#doctor').value,
        scheduled_at: `${$('#date').value}T${$('#hour').value}:00`,
        reason: $('#reason').value,
    };
    try {
        await api('/appointments/', { method: 'POST', body });
        showMsg('Вы записаны!');
        $('#reason').value = '';
        loadHistory();
    } catch (err) {
        showMsg(err.message, true);
    }
};

// История посещений (с пагинацией)
async function loadHistory(page = 1) {
    const data = await api('/appointments/?page=' + page);
    let html = '';
    for (const a of data.results) {
        const isPast = new Date(a.scheduled_at) < new Date();
        let action;
        if (!isPast) {
            action = `<button class="danger" onclick="cancel(${a.id})">Отменить запись</button>`;
        } else if (a.rating) {
            action = `<span>Ваша оценка: ★ ${a.rating}</span>`;
        } else {
            action = `<select onchange="rate(${a.id}, this.value)"><option value="">Оценить приём</option>
                <option>5</option><option>4</option><option>3</option><option>2</option><option>1</option></select>`;
        }
        html += `<div class="card item"><div><b>${esc(a.doctor_name)}</b> — ${fmt(a.scheduled_at)}
            <div class="muted">${esc(a.reason)}</div></div><div>${action}</div></div>`;
    }
    $('#history').innerHTML = html || '<p class="muted">Записей пока нет</p>';
    $('#pager').innerHTML = pager(data, page, loadHistory);
}

// Удалить запись
async function cancel(id) {
    if (confirm('Удалить запись?')) {
        await api(`/appointments/${id}/`, { method: 'DELETE' });
        loadHistory();
    }
}

// Выставить оценку (PATCH меняет только одно поле)
async function rate(id, value) {
    if (value) {
        await api(`/appointments/${id}/`, { method: 'PATCH', body: { rating: Number(value) } });
        loadHistory();
    }
}

Promise.all([loadProfile(), loadDoctors(), loadHistory()]).catch((e) => showMsg(e.message, true));
