const form = document.getElementById('design-form');
const message = document.getElementById('message');
const drawing = document.getElementById('drawing');
const list = document.getElementById('design-list');
let editingId = null;

function values() {
  const data = Object.fromEntries(new FormData(form).entries());
  for (const key of ['capacity_t','span_m','lifting_height_m','end_approach_m']) {
    data[key] = Number(data[key]);
  }
  return data;
}
function showMessage(text, isError=false) {
  message.textContent = text;
  message.style.color = isError ? '#a33' : '#187044';
}
async function api(url, options={}) {
  const response = await fetch(url, options);
  const type = response.headers.get('content-type') || '';
  const body = type.includes('application/json') ? await response.json() : await response.text();
  if (!response.ok) {
    const detail = body.fields ? Object.entries(body.fields).map(([k,v])=>`${k}: ${v}`).join(' · ') : body.error || 'Request failed';
    throw new Error(detail);
  }
  return body;
}
async function preview() {
  try {
    const svg = await api('/api/preview', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(values())});
    drawing.innerHTML = svg;
    showMessage('Preview generated.');
  } catch (error) { showMessage(error.message, true); }
}
async function refreshList() {
  try {
    const result = await api('/api/designs');
    if (!result.items.length) { list.innerHTML = '<p class="empty">No saved designs yet.</p>'; return; }
    list.replaceChildren();
    result.items.forEach(item => {
      const row = document.createElement('div'); row.className = 'design-row';
      const info = document.createElement('div');
      const title = document.createElement('strong'); title.textContent = item.name;
      const meta = document.createElement('small'); meta.textContent = `${item.capacity_t} t · ${item.span_m} m span · ${item.lifting_height_m} m lift`;
      info.append(title, meta);
      const actions = document.createElement('div');
      const open = document.createElement('button'); open.className='secondary'; open.textContent='Open'; open.addEventListener('click',()=>openDesign(item.id));
      const view = document.createElement('button'); view.textContent='Drawing'; view.addEventListener('click',()=>loadDrawing(item.id));
      const remove = document.createElement('button'); remove.className='secondary'; remove.textContent='Delete';
      remove.style.backgroundColor='#fee2e2'; remove.style.color='#991b1b';
      remove.addEventListener('click',()=>deleteDesign(item.id,item.name));
      actions.append(open,view,remove); row.append(info,actions); list.append(row);
    });
  } catch(error) { list.textContent = error.message; }
}
async function openDesign(id) {
  try {
    const {item} = await api(`/api/designs/${id}`);
    for (const [key,value] of Object.entries(item)) if (form.elements[key]) form.elements[key].value = value;
    editingId = id; document.getElementById('save').textContent='Update design';
    await loadDrawing(id); showMessage(`Opened ${item.name}.`);
  } catch(error) { showMessage(error.message,true); }
}
async function loadDrawing(id) {
  try { const svg = await api(`/api/designs/${id}/drawing`); drawing.innerHTML=svg; }
  catch(error) { showMessage(error.message,true); }
}
function resetEditor() {
  form.reset();
  editingId = null;
  document.getElementById('save').textContent = 'Save design';
  drawing.innerHTML = '<p class="empty">Generate a preview to see the drawing.</p>';
}
async function deleteDesign(id,name) {
  if (!window.confirm(`Delete "${name}"? This cannot be undone.`)) return;
  try {
    await api(`/api/designs/${id}`, {method:'DELETE'});
    if (editingId === id) resetEditor();
    showMessage(`Deleted ${name}.`);
    await refreshList();
  } catch(error) { showMessage(error.message,true); }
}
document.getElementById('preview').addEventListener('click',preview);
document.getElementById('new-design').addEventListener('click',()=>{
  resetEditor();
  showMessage('Ready for a new design.');
});
document.getElementById('refresh').addEventListener('click',refreshList);
form.addEventListener('submit',async event=>{
  event.preventDefault();
  const id = editingId;
  try {
    const result = await api(id ? `/api/designs/${id}` : '/api/designs', {
      method:id?'PUT':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(values())
    });
    editingId=result.item.id; document.getElementById('save').textContent='Update design';
    showMessage(id?'Design updated successfully.':'Design saved successfully.');
    await loadDrawing(result.item.id); await refreshList();
  } catch(error) { showMessage(error.message,true); }
});
refreshList();
