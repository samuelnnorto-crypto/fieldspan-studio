import { $, $$, request, icon } from './common.js'

const menu = $('#menu')
function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open))
  menu.innerHTML = icon(open ? 'x' : 'menu')
  $('.mast').classList.toggle('expanded', open)
}
menu.onclick = () => setMenu(menu.getAttribute('aria-expanded') !== 'true')
$$('#nav a').forEach((link) => (link.onclick = () => setMenu(false)))
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') setMenu(false)
})

let index = 0
function show(pos) {
  const slides = $$('.hero-img')
  index = (pos + slides.length) % slides.length
  slides.forEach((s, i) => {
    s.classList.toggle('current', i === index)
    s.setAttribute('aria-hidden', String(i !== index))
    $$('.project-link')[i].hidden = i !== index
  })
  $('.track span').style.width = ((index + 1) / slides.length) * 100 + '%'
  $('#slot').textContent = ('0' + (index + 1)).slice(-2)
}
if ($('#prev')) {
  $('#prev').onclick = () => show(index - 1)
  $('#next').onclick = () => show(index + 1)
  let start
  $('.hero').addEventListener(
    'touchstart',
    (e) => {
      start = e.touches[0]
    },
    { passive: true },
  )
  $('.hero').addEventListener('touchend', (e) => {
    if (!start) return
    const x = start.clientX - e.changedTouches[0].clientX,
      y = start.clientY - e.changedTouches[0].clientY
    if (Math.abs(x) > 60 && Math.abs(x) > 2 * Math.abs(y)) show(index + (x > 0 ? 1 : -1))
  })
}
$$('[data-filter]').forEach(
  (button) =>
    (button.onclick = () => {
      $$('[data-filter]').forEach((b) => b.setAttribute('aria-pressed', String(button === b)))
      const filter = button.dataset.filter
      $$('.work-card').forEach(
        (card) => (card.hidden = filter !== 'All' && filter !== card.dataset.sector),
      )
    }),
)
const dialog = $('#quote'),
  form = $('#brief'),
  issue = $('#issue')
let key = crypto.randomUUID()
$$('[data-inquire]').forEach(
  (button) =>
    (button.onclick = () => {
      setMenu(false)
      if (button.dataset.inquire) form.elements.service.value = button.dataset.inquire
      if ($('#thanks').hidden === false) {
        $('#form-body').hidden = false
        $('#thanks').hidden = true
      }
      dialog.showModal()
      dialog.scrollTop = 0
    }),
)
$$('.close').forEach((el) => (el.onclick = () => dialog.close()))
dialog.addEventListener('click', (event) => {
  if (event.target === dialog && event.clientX < dialog.getBoundingClientRect().left) dialog.close()
})
form.onsubmit = async (event) => {
  event.preventDefault()
  const submit = $('button[type=submit]', form)
  if (submit.disabled) return
  submit.disabled = true
  issue.hidden = true
  try {
    const body = Object.fromEntries(new FormData(form))
    body.request_id = key
    const data = await request('/api/inquiries', { body })
    $('#ref').textContent = data.reference
    $('#form-body').hidden = true
    $('#thanks').hidden = false
    form.reset()
    key = crypto.randomUUID()
    $('#thanks button').focus()
  } catch (err) {
    issue.hidden = false
    issue.textContent = err.message
  } finally {
    submit.disabled = false
  }
}
