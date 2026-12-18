// JavaScript for the MHC entry page

const $ = (id) => document.getElementById(id);
const form = $('mhcForm');

// ---------- 1. PRNO auto-complete (FR-04) and employee details (EP-01) ----------
$('prno').addEventListener('input', async () => {
  const text = $('prno').value;
  if (!text) return;
  const res = await fetch('/api/employees?q=' + encodeURIComponent(text));
  const list = await res.json();
  $('employeeList').innerHTML = list.map(e => `<option value="${e.prno}">${e.name} - ${e.dept}</option>`).join('');
});
$('prno').addEventListener('change', loadEmployee);

async function loadEmployee() {
  const fields = ['name', 'age', 'dept', 'intercom', 'shift', 'mobile'];
  const prno = $('prno').value.trim();
  const res = await fetch('/api/employee/' + prno);
  const emp = await res.json();
  if (!res.ok) {
    alert(emp.error);
    fields.forEach(f => $(f).value = '');
    return;
  }
  fields.forEach(f => $(f).value = emp[f]);
}
if ($('prno').value && !$('name').value) loadEmployee();   // PRNO came from dashboard

// ---------- 2. Status logic (same rules as fields.py) ----------
function bmiStatus(v) { if (!v) return ''; return v < 18.5 ? 'Underweight' : v < 25 ? 'Normal' : v < 30 ? 'Overweight' : 'Obese'; }
function cbgStatus(v) { if (!v) return ''; return v < 3.9 ? 'Low' : v < 7.8 ? 'Normal' : v < 11.1 ? 'Borderline' : 'High'; }
function bpStatus(bp) {
  const [s, d] = bp.split('/').map(Number);
  if (!s || !d) return '';
  return (s >= 140 || d >= 90) ? 'High' : (s >= 120 || d >= 80) ? 'Borderline' : 'Normal';
}
function showStatus(name, text) {
  $('status_' + name).innerHTML = text ? `<span class="badge badge-${text}">${text}</span>` : '';
}

// ---------- 3. Calculations while typing (EP-03, EP-04, EP-05, EP-06) ----------
form.addEventListener('input', (e) => {
  const name = e.target.name;

  if (name === 'height' || name === 'weight') {
    const h = $('height').value / 100, w = $('weight').value;
    $('bmi').value = (h && w) ? (w / (h * h)).toFixed(1) : '';
    showStatus('bmi', bmiStatus($('bmi').value));
  }
  if (name === 'waist' || name === 'hip') {
    $('ratio').value = ($('waist').value && $('hip').value) ? ($('waist').value / $('hip').value).toFixed(2) : '';
  }
  if (name === 'cbg') showStatus('cbg', cbgStatus($('cbg').value));
  if (name === 'bp') {
    // BP mask: only numbers and "/", max 7 characters (120/80)
    let v = $('bp').value.replace(/[^0-9/]/g, '');
    if (v.length > 3 && !v.includes('/')) v = v.slice(0, 3) + '/' + v.slice(3);
    $('bp').value = v.slice(0, 7);
    showStatus('bp', bpStatus($('bp').value));
  }
});

// ---------- 4. Show remarks box only when needed (EP-08) ----------
function updateRemarks() {
  document.querySelectorAll('[data-show-field]').forEach(box => {
    const chosen = form.querySelector(`input[name="${box.dataset.showField}"]:checked`);
    const show = chosen && box.dataset.showValues.split(',').includes(chosen.value);
    box.style.display = show ? 'block' : 'none';
    if (!show) box.querySelector('input').value = '';
  });
}
form.addEventListener('change', updateRemarks);

// ---------- 5. Validation (EP-09, EP-10) ----------
const LIMITS = {
  height: [100, 250], weight: [20, 250], cbg: [1, 35], pulse: [30, 200], spo2: [50, 100], temp: [90, 110],
  male_children: [0, 15], female_children: [0, 15], waist: [40, 200], hip: [50, 200], inspiration: [50, 160], expiration: [50, 160]
};

function checkStep(step) {
  const errors = [];
  if (step === 1) {
    if (!$('name').value) errors.push('Enter a valid PRNO');
    if (!$('mhc_date').value) errors.push('MHC Done Date is required');
    if ($('bp').value && !/^\d{2,3}\/\d{2,3}$/.test($('bp').value)) errors.push('BP must be like 120/80');
  } else {
    if (!$('officer').value) errors.push('Please select the Medical Officer');
  }
  for (const f in LIMITS) {
    if (!$('step' + step).contains($(f))) continue;   // only the fields of this step
    const v = $(f).value, [min, max] = LIMITS[f];
    if (v && (Number(v) < min || Number(v) > max)) errors.push(`${$(f).previousElementSibling.previousElementSibling.innerText} must be between ${min} and ${max}`);
  }
  if (errors.length) alert('Please correct:\n- ' + errors.join('\n- '));
  return errors.length === 0;
}

// ---------- 6. Step 1 -> Next -> Step 2 -> Submit ----------
function next() {
  if (checkStep(1)) showStep(2);
}

function showStep(n) {
  $('step1').style.display = n === 1 ? 'block' : 'none';
  $('step2').style.display = n === 2 ? 'block' : 'none';
  $('nextBtn').style.display = n === 1 ? 'inline-block' : 'none';
  $('submitBtn').style.display = n === 2 ? 'inline-block' : 'none';
  $('stepBox1').className = n === 1 ? 'step active' : 'step done';
  $('stepBox2').className = n === 2 ? 'step active' : 'step';
  scrollTo(0, 0);
}

function goBack() {   // EP-14
  if ($('step2').style.display === 'block') showStep(1);
  else location.href = '/dashboard';
}

form.addEventListener('submit', (e) => {
  if (!checkStep(2)) e.preventDefault();
});

// ---------- 7. On page load ----------
updateRemarks();
showStatus('bmi', bmiStatus($('bmi').value));
showStatus('cbg', cbgStatus($('cbg').value));
showStatus('bp', bpStatus($('bp').value));
