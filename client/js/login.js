/* Вход и регистрация */
const forms = { login: $('#login-form'), reg: $('#reg-form') };
function tab(name) {
    forms.login.style.display = name === 'login' ? '' : 'none';
    forms.reg.style.display = name === 'reg' ? '' : 'none';
    $('#t-login').className = name === 'login' ? '' : 'ghost';
    $('#t-reg').className = name === 'reg' ? '' : 'ghost';
}
$('#t-login').onclick = () => tab('login'); $('#t-reg').onclick = () => tab('reg');

async function login(username, password) {
    Auth.save(await api('/token/', { method: 'POST', body: { username, password } }));
    const me = await api('/me/');
    localStorage.setItem('is_staff', me.is_staff);
    location.href = me.is_staff ? 'admin.html' : 'cabinet.html';
}
const data = (f) => Object.fromEntries(new FormData(f));

forms.login.onsubmit = async (e) => {
    e.preventDefault(); const d = data(forms.login);
    try { await login(d.username, d.password); } catch (err) { showMsg('Неверный логин или пароль', true); }
};
forms.reg.onsubmit = async (e) => {
    e.preventDefault(); const d = data(forms.reg);
    try { await api('/register/', { method: 'POST', body: d }); await login(d.username, d.password); }
    catch (err) { showMsg(err.message, true); }
};
