# The 16 sections of the MHC form (from the BRD) and the status logic.
# Each field: (label, name, type, options)
# types: text, num, date, ro (read-only), select, radio (one choice), check (checkboxes), area (textarea),
#        normal (Normal tick + text), cond (disease tick + status), family (ticks + status + remarks),
#        lr (Right / Left panels side by side), officer (Medical Officer dropdown)

YN = ['Yes', 'No']
NA = ['Normal', 'Abnormal']
COND_STATUS = ['Controlled', 'Uncontrolled', 'On treatment']

SECTIONS = [
    {'step': 1, 'title': 'Employee Details', 'icon': 'person-vcard', 'fields': [
        ('PRNO', 'prno', 'text', None), ('Name', 'name', 'ro', None), ('Age', 'age', 'ro', None),
        ('Dept', 'dept', 'ro', None), ('Intercom', 'intercom', 'ro', None), ('Shift', 'shift', 'ro', None),
        ('Mobile No', 'mobile', 'ro', None), ('Height (cm)', 'height', 'num', None), ('Weight (kg)', 'weight', 'num', None),
        ('BMI', 'bmi', 'ro', None), ('CBG (mmol/L)', 'cbg', 'num', None),
        ('Blood Group', 'blood_group', 'select', ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
        ('MHC Done Date', 'mhc_date', 'date', None)]},
    {'step': 1, 'title': 'Complaints', 'icon': 'chat-left-text', 'fields': [
        ('Complaints', 'complaints', 'text', None), ('Appetite', 'appetite', 'text', None), ('Bowel', 'bowel', 'text', None),
        ('Bladder', 'bladder', 'text', None), ('Sleep', 'sleep', 'text', None), ('Doctor referral', 'referral', 'radio', YN),
        ('Referred to', 'referral_details', 'text', None)]},
    {'step': 1, 'title': 'Medical History', 'icon': 'clipboard2-pulse', 'fields': [
        ('Conditions', 'medical', 'cond', ['Diabetes', 'Hypertension', 'Heart', 'Dyslipidemia', 'Cancer',
                                           'Mental Health', 'Neuro', 'ENT', 'Thyroid', 'Bronchial Asthma']),
        ('Others', 'medical_others', 'text', None)]},
    {'step': 1, 'title': 'Personal History', 'icon': 'person-heart', 'fields': [
        ('Married', 'married', 'radio', YN), ('Male children', 'male_children', 'num', None),
        ('Female children', 'female_children', 'num', None),
        ('Habits', 'habits', 'check', ['Veg Diet', 'Alcohol', 'Tobacco', 'Smoking', 'Physical Activity']),
        ('Allergy', 'allergy', 'radio', ['Drug', 'Food', 'Nil']), ('Allergy details', 'allergy_details', 'text', None)]},
    {'step': 1, 'title': 'Family History', 'icon': 'people', 'fields': [
        ('Father', 'father', 'family', ['DM', 'HTN', 'CAD', 'Thyroid', 'Bronchial Asthma', 'Dyslipidemia']),
        ('Mother', 'mother', 'family', ['DM', 'HTN', 'CAD', 'Thyroid', 'Bronchial Asthma', 'Dyslipidemia'])]},
    {'step': 1, 'title': 'Surgical History', 'icon': 'bandaid', 'fields': [('Surgical history', 'surgical', 'area', None)]},
    {'step': 1, 'title': 'General Examination', 'icon': 'heart-pulse', 'fields': [
        ('Pulse (/min)', 'pulse', 'num', None), ('Pulse rhythm', 'pulse_rhythm', 'radio', ['Regular', 'Irregular']),
        ('Peripheral pulses equally felt', 'peripheral', 'radio', YN), ('BP (e.g. 120/80)', 'bp', 'text', None),
        ('SpO2 (%)', 'spo2', 'num', None), ('Temperature (°F)', 'temp', 'num', None),
        ('Anaemia', 'anaemia', 'radio', YN), ('Clubbing', 'clubbing', 'radio', YN), ('Edema', 'edema', 'radio', YN),
        ('Cyanosis', 'cyanosis', 'radio', YN), ('Icterus', 'icterus', 'radio', YN), ('Lymphadenopathy', 'lymph', 'radio', YN)]},

    {'step': 2, 'title': 'Nodes', 'icon': 'diagram-3', 'fields': [
        ('Axillary', 'axillary', 'radio', YN), ('Axillary details', 'axillary_details', 'text', None),
        ('Inguinal', 'inguinal', 'radio', YN), ('Inguinal details', 'inguinal_details', 'text', None),
        ('Waist (cm)', 'waist', 'num', None), ('Hip (cm)', 'hip', 'num', None), ('Waist / Hip ratio', 'ratio', 'ro', None)]},
    {'step': 2, 'title': 'Chest', 'icon': 'lungs', 'fields': [
        ('Inspiration (cm)', 'inspiration', 'num', None), ('Expiration (cm)', 'expiration', 'num', None)]},
    {'step': 2, 'title': 'CVS', 'icon': 'heart', 'fields': [
        ('Heart sounds', 'heart_sounds', 'radio', NA), ('Heart sounds details', 'heart_details', 'text', None),
        ('Murmurs', 'murmurs', 'radio', YN)]},
    {'step': 2, 'title': 'Respiratory', 'icon': 'wind', 'fields': [
        ('Findings', 'respiratory', 'check', ['Air entry normal', 'Breath sounds normal', 'Percussion normal', 'Added sounds'])]},
    {'step': 2, 'title': 'Abdomen', 'icon': 'circle-square', 'fields': [
        ('Soft', 'soft', 'radio', YN), ('Tenderness', 'tenderness', 'radio', YN), ('Tenderness details', 'tenderness_details', 'text', None),
        ('Organomegaly', 'organomegaly', 'radio', YN), ('Organomegaly details', 'organomegaly_details', 'text', None)]},
    {'step': 2, 'title': 'CNS', 'icon': 'activity', 'fields': [
        ('Higher function', 'higher_function', 'radio', NA), ('Higher function remarks', 'higher_remarks', 'text', None),
        ('Cranial nerves', 'cranial', 'radio', NA), ('Sensory system', 'sensory', 'radio', NA),
        ('Tone', 'tone', 'normal', None), ('Power', 'power', 'normal', None), ('Reflexes', 'reflexes', 'normal', None),
        ('Knee', 'knee', 'normal', None), ('Ankle', 'ankle', 'normal', None), ('Supinator', 'supinator', 'normal', None),
        ('Biceps', 'biceps', 'normal', None), ('Triceps', 'triceps', 'normal', None), ('Co-ordination', 'coordination', 'normal', None)]},
    {'step': 2, 'title': 'Eye', 'icon': 'eye', 'fields': [
        ('Eye', 'eye', 'lr', [('Appearance', 'eye_app'), ('Movements', 'eye_mov'), ('Fundus', 'fundus')]),
        ('Any other', 'eye_other', 'text', None), ('Abnormalities', 'eye_abnormal', 'radio', YN),
        ('Abnormality remarks', 'eye_remarks', 'text', None)]},
    {'step': 2, 'title': 'Ears', 'icon': 'ear', 'fields': [
        ('Ear', 'ear', 'lr', [('External ear', 'ext_ear'), ('Tympanic membrane', 'tm')]),
        ('Rinne', 'rinne', 'check', ['Right +ve', 'Left +ve']), ('Weber', 'weber', 'check', ['Central', 'Lateralised'])]},
    {'step': 2, 'title': 'Review and Diagnosis', 'icon': 'clipboard2-check', 'fields': [
        ('Review', 'review', 'area', None), ('Diagnosis', 'diagnosis', 'area', None),
        ('Medical Officer', 'officer', 'officer', None)]},
]

# EP-08: a remarks box is shown only when its option is selected.  box -> (field, options that need it)
SHOW_IF = {
    'referral_details': ('referral', ['Yes']),
    'allergy_details': ('allergy', ['Drug', 'Food']),
    'axillary_details': ('axillary', ['Yes']),
    'inguinal_details': ('inguinal', ['Yes']),
    'heart_details': ('heart_sounds', ['Abnormal']),
    'tenderness_details': ('tenderness', ['Yes']),
    'organomegaly_details': ('organomegaly', ['Yes']),
    'higher_remarks': ('higher_function', ['Abnormal']),
    'eye_remarks': ('eye_abnormal', ['Yes']),
}

# EP-10: allowed range for every number field
LIMITS = {'height': (100, 250), 'weight': (20, 250), 'cbg': (1, 35), 'pulse': (30, 200), 'spo2': (50, 100),
          'temp': (90, 110), 'male_children': (0, 15), 'female_children': (0, 15), 'waist': (40, 200),
          'hip': (50, 200), 'inspiration': (50, 160), 'expiration': (50, 160)}

# fields whose value is a list (several boxes can be ticked)
LIST_TYPES = ['check', 'cond', 'family']


# ---------- Status logic (EP-03, EP-05, FR-06) ----------
def bmi_status(bmi):
    if not bmi:
        return ''
    bmi = float(bmi)
    if bmi < 18.5: return 'Underweight'
    if bmi < 25:   return 'Normal'
    if bmi < 30:   return 'Overweight'
    return 'Obese'


def bp_status(bp):
    try:
        sys_bp, dia_bp = [int(x) for x in bp.split('/')]
    except (ValueError, AttributeError):
        return ''
    if sys_bp >= 140 or dia_bp >= 90: return 'High'
    if sys_bp >= 120 or dia_bp >= 80: return 'Borderline'
    return 'Normal'


def cbg_status(cbg):
    if not cbg:
        return ''
    cbg = float(cbg)
    if cbg < 3.9:  return 'Low'
    if cbg < 7.8:  return 'Normal'
    if cbg < 11.1: return 'Borderline'
    return 'High'


# ---------- Record view: (label, value) rows of one section ----------
def as_list(v):
    if not v:
        return []
    return v if isinstance(v, list) else [v]


def normal_text(d, name):
    """'Normal' tick + text -> 'Normal - text'."""
    text = d.get(name, '')
    if d.get(name + '_normal'):
        return 'Normal' + (' - ' + text if text else '')
    return text


def section_rows(sec, d):
    rows = []
    for label, name, ftype, options in sec['fields']:
        if ftype == 'lr':
            for item_label, item in options:
                rows.append((item_label + ' - Right', normal_text(d, item + '_r')))
                rows.append((item_label + ' - Left', normal_text(d, item + '_l')))
            rows.append(('Notes - Right', d.get(name + '_notes_r', '')))
            rows.append(('Notes - Left', d.get(name + '_notes_l', '')))
        elif ftype == 'family':
            # FR-10: diseases / status / remarks joined with " / ", blanks skipped
            parts = [', '.join(as_list(d.get(name))), d.get(name + '_status', ''), d.get(name + '_remarks', '')]
            rows.append((label, ' / '.join(p for p in parts if p)))
        elif ftype == 'cond':
            items = []
            for c in as_list(d.get(name)):
                status = d.get(name + '_' + c, '')
                items.append(c + (' (' + status + ')' if status else ''))
            rows.append((label, ', '.join(items)))
        elif ftype == 'normal':
            rows.append((label, normal_text(d, name)))
        elif ftype == 'check':
            rows.append((label, ', '.join(as_list(d.get(name)))))
        else:
            value = d.get(name, '')
            if value and name == 'bmi': value += ' (' + bmi_status(value) + ')'
            if value and name == 'bp':  value += ' (' + bp_status(value) + ')'
            if value and name == 'cbg': value += ' (' + cbg_status(value) + ')'
            rows.append((label, value))
    # FR-09: dash for blank values
    return [(label, value if value else '-') for label, value in rows]
