// Список врачей клиники (с пагинацией)
async function load(page = 1) {
    const data = await api('/doctors/?page=' + page);
    let html = '';
    for (const d of data.results) {
        html += `<div class="card"><b>${esc(d.full_name)}</b>
            <div class="muted">${esc(d.specialty)}</div><div>${esc(d.bio)}</div></div>`;
    }
    $('#list').innerHTML = html;
    $('#pager').innerHTML = pager(data, page, load);
}
load().catch((e) => showMsg(e.message, true));
