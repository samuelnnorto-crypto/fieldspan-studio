import { $, request, escapeHTML as esc, toast } from './common.js'

const auth = $('#login')
const list = $('#records'),
  form = $('#tracking')
let leads = [],
  selected = null,
  featured,
  dirty = false
const date = (v, short = false) =>
  new Date(v).toLocaleDateString(
    'en-US',
    short ? { month: 'short', day: 'numeric' } : { day: 'numeric', month: 'short', year: 'numeric' },
  )
function displayError(error) {
  if (error.status === 401) return location.reload()
  toast(error.message, true)
}
function renderList() {
  const query = $('#search').value.trim().toLowerCase()
  const stage = $('#stage').value
  const records = leads.filter(
    (row) =>
      (!stage || row.stage === stage) &&
      ($('#samples').checked || !row.sample) &&
      [row.ref, row.name, row.email, row.service, row.company, row.details]
        .join(' ')
        .toLowerCase()
        .includes(query),
  )
  if (!records.some((r) => r.ref === selected?.ref) && !dirty) selected = records[0]
  $('#count').textContent = records.length + (records.length === 1 ? ' inquiry' : ' inquiries')
  list.innerHTML = records
    .map(
      (r) => `<button class="row" data-ref="${esc(r.ref)}" aria-pressed="${r.ref === selected?.ref}">
    <span><b>${esc(r.company || r.name)}</b><small>${date(r.created, true)}</small></span>
    <span><span>${esc(r.service)}</span><span class="badge ${esc(r.stage)}">${esc(r.stage)}</span></span>
    <small>${r.sample ? 'Demo · ' : ''}${esc(r.ref)} · ${esc(r.name)}</small></button>`,
    )
    .join('')
  if (!records.length) list.textContent = 'No matches'
  if (!dirty) showDetail()
}
function showDetail() {
  const row = selected
  $('#empty').hidden = !!row
  $('#lead').hidden = !row
  if (!row) return
  const values = {
    id: row.ref,
    date: date(row.created),
    title: row.company || row.name,
    email: row.name + ' · ' + row.email,
    service: row.service,
    location: row.location || 'Unspecified',
    budget: row.budget,
    source: row.sample ? 'Fictional sample' : 'Local project form',
    summary: row.details,
  }
  for (const [key, value] of Object.entries(values)) $('#' + key).textContent = value
  form.elements.stage.value = row.stage
  form.elements.notes.value = row.notes
}
async function load(id) {
  try {
    const data = await request('/api/desk')
    leads = data.leads
    featured = data.featured
    selected = leads.find((r) => r.ref === id)
    renderList()
  } catch (err) {
    displayError(err)
  }
}
if (auth) {
  auth.onsubmit = async (event) => {
    event.preventDefault()
    try {
      await request('/api/login', { body: { key: auth.elements.key.value } })
      location.reload()
    } catch (err) {
      $('#alert').textContent = err.message
    }
  }
} else {
  list.onclick = (e) => {
    const ref = e.target.closest('[data-ref]')?.dataset.ref
    if (!ref || (dirty && !confirm('Discard unsaved changes?'))) return
    dirty = false
    selected = leads.find((l) => l.ref === ref)
    renderList()
    if (matchMedia('(max-width:850px)').matches) $('#detail').scrollIntoView({ block: 'start' })
  }
  $('#logout').onclick = async () => {
    if (dirty && !confirm('Discard unsaved changes and sign out?')) return
    try {
      await request('/api/logout', { method: 'POST' })
      dirty = false
      location.reload()
    } catch (e) {
      displayError(e)
    }
  }
  form.oninput = () => {
    dirty = true
  }
  window.addEventListener('beforeunload', (e) => {
    if (dirty) {
      e.preventDefault()
      e.returnValue = ''
    }
  })
  form.onsubmit = async (e) => {
    e.preventDefault()
    const body = Object.fromEntries(new FormData(form))
    const { ref, version } = selected
    const submit = $('button', form)
    submit.disabled = true
    try {
      await request('/api/leads/' + ref, { method: 'PATCH', body: { ...body, version } })
      dirty = false
      await load(ref)
      toast('Changes saved to ' + ref)
    } catch (err) {
      displayError(err)
    } finally {
      submit.disabled = false
    }
  }
  $('#search').oninput = $('#samples').onchange = $('#stage').onchange = renderList
  $('#feature').onclick = () => {
    $('#choose').elements.id.value = featured
    $('#home').showModal()
  }
  $('#home .circle').onclick = () => $('#home').close()
  $('#choose').onsubmit = async (e) => {
    e.preventDefault()
    try {
      const id = e.target.elements.id.value
      await request('/api/featured', { method: 'PUT', body: { id } })
      featured = id
      $('#home').close()
      toast('Homepage updated. Open the site to preview it.')
    } catch (err) {
      $('#home').close()
      displayError(err)
    }
  }
  load()
}
