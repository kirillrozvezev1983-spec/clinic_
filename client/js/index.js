/* Домашняя страница: события, акции, альбом (доступны без входа) */
async function load() {
    const [ev, pr, gal] = await Promise.all([api('/announcements/?kind=event'), api('/announcements/?kind=promo'), api('/gallery/')]);
    const card = (a) => `<div class="card"><span class="badge ${a.kind}">${a.kind === 'promo' ? 'Акция' : 'Событие'}</span>
        <h3>${esc(a.title)}</h3><p>${esc(a.text)}</p><span class="muted">${fmt(a.created_at)}</span></div>`;
    $('#events').innerHTML = ev.results.map(card).join('') || '<p class="muted">Нет событий</p>';
    $('#promos').innerHTML = pr.results.map(card).join('') || '<p class="muted">Нет акций</p>';
    $('#gallery').innerHTML = gal.results.map((g) => `<div class="card"><img src="${esc(g.image_url)}" alt=""><div class="muted">${esc(g.title)}</div></div>`).join('');
}
load().catch((e) => showMsg('Не удалось подключиться к API: ' + e.message, true));
