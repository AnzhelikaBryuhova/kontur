const toggle = document.querySelector('.menu-toggle');
const nav = document.querySelector('.main-nav');
toggle.addEventListener('click', () => {
  const open = toggle.getAttribute('aria-expanded') === 'true';
  toggle.setAttribute('aria-expanded', String(!open));
  nav.classList.toggle('is-open', !open);
});
nav.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  nav.classList.remove('is-open');
  toggle.setAttribute('aria-expanded', 'false');
}));

const form = document.querySelector('#briefForm');
const statusLine = document.querySelector('#formStatus');
form.addEventListener('submit', async event => {
  event.preventDefault();
  const button = form.querySelector('button');
  button.disabled = true;
  statusLine.textContent = 'Отправляем заявку…';
  try {
    const response = await fetch('/api/brief', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(Object.fromEntries(new FormData(form).entries()))
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'Не удалось отправить заявку.');
    statusLine.textContent = result.message;
    form.reset();
  } catch (error) {
    statusLine.textContent = error.message || 'Ошибка соединения с сервером.';
  } finally {
    button.disabled = false;
  }
});
