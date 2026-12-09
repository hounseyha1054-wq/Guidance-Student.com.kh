/**
 * layout.js — Shared page shell for signed-in pages: sidebar, top bar, profile
 * editor, toasts and confirm dialogs. Load after api.js and before theme-lang.js.
 *
 * A page provides this skeleton and calls startPage({...}):
 *   <div class="app-shell">
 *     <aside class="app-sidebar" id="appSidebar"></aside>
 *     <div class="app-main">
 *       <header class="app-topbar" id="appTopbar"></header>
 *       <main class="app-content"> ...page content... </main>
 *     </div>
 *   </div>
 */

// ── i18n helpers (dictionaries live in theme-lang.js) ────────────────────────
function currentLang() {
    return (window.getCurrentLang && window.getCurrentLang()) || localStorage.getItem('sg_lang') || 'en';
}
function t(key, fallback) {
    const dict = (window.translations && window.translations[currentLang()]) || {};
    return dict[key] || fallback || key;
}
function trCareer(name) {
    if (!name) return '';
    return window.translateCareer ? (window.translateCareer(name, currentLang()) || name) : name;
}
function trCategory(name) {
    if (!name) return '';
    return window.translateCategory ? (window.translateCategory(name, currentLang()) || name) : name;
}
function trQuestion(text) {
    if (!text) return '';
    return window.translateQuestion ? (window.translateQuestion(text, currentLang()) || text) : text;
}
/** Re-apply data-i18n translations after injecting new markup. */
function refreshI18n(root) {
    const dict = (window.translations && window.translations[currentLang()]) || {};
    (root || document).querySelectorAll('[data-i18n]').forEach(el => {
        const value = dict[el.getAttribute('data-i18n')];
        if (value) el.textContent = value;
    });
    (root || document).querySelectorAll('[data-i18n-placeholder]').forEach(el => {
        const value = dict[el.getAttribute('data-i18n-placeholder')];
        if (value) el.setAttribute('placeholder', value);
    });
}

// ── Tables on phones ─────────────────────────────────────────────────────────
// On a narrow screen app.css shows each table row as a card. Every cell then needs its
// column name, which is copied here from the header into data-label, and kept up to date
// when rows are redrawn or the language changes.
function labelTables(root) {
    (root || document).querySelectorAll('table.data-table').forEach(table => {
        const heads = Array.from(table.querySelectorAll('thead th')).map(th => th.textContent.trim());
        table.querySelectorAll('tbody tr').forEach(row => {
            Array.from(row.children).forEach((cell, i) => {
                if (cell.hasAttribute('colspan') || !heads[i]) return;
                if (cell.getAttribute('data-label') !== heads[i]) cell.setAttribute('data-label', heads[i]);
            });
        });
    });
}
document.addEventListener('DOMContentLoaded', () => {
    let queued = false;
    const run = () => { queued = false; labelTables(); };
    new MutationObserver(() => { if (!queued) { queued = true; requestAnimationFrame(run); } })
        .observe(document.body, { childList: true, subtree: true, characterData: true });
    window.addEventListener('languageChanged', () => setTimeout(labelTables, 0));
    labelTables();
});

// ── Dates (the API sends UTC timestamps without a zone suffix) ───────────────
function parseDate(iso) {
    if (!iso) return null;
    const s = String(iso);
    const d = new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(s) ? s : s + 'Z');
    return isNaN(d) ? null : d;
}
function fmtDate(iso) {
    const d = parseDate(iso);
    return d ? d.toLocaleDateString(currentLang() === 'kh' ? 'km-KH' : 'en-GB', { day: 'numeric', month: 'short', year: 'numeric' }) : '—';
}
function fmtDateTime(iso) {
    const d = parseDate(iso);
    return d ? d.toLocaleString(currentLang() === 'kh' ? 'km-KH' : 'en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—';
}

// ── People ───────────────────────────────────────────────────────────────────
function displayName(p) {
    if (!p) return '';
    if (p.full_name) return p.full_name;
    const full = [p.first_name, p.last_name].filter(Boolean).join(' ').trim();
    return full || p.username || '';
}
const AVATAR_COLORS = ['#6366f1', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#14b8a6', '#ec4899'];
function avatarHtml(p, sizeClass) {
    const cls = 'avatar' + (sizeClass ? ' ' + sizeClass : '');
    const name = displayName(p) || '?';
    if (p && p.profile_image) {
        return `<img class="${cls}" src="${esc(API_BASE + p.profile_image)}" alt="">`;
    }
    const parts = name.trim().split(/\s+/);
    const initials = (parts.length > 1 ? parts[0][0] + parts[parts.length - 1][0] : name.slice(0, 2));
    let hash = 0;
    for (const ch of name) hash = (hash * 31 + ch.codePointAt(0)) >>> 0;
    return `<span class="${cls}" style="background:${AVATAR_COLORS[hash % AVATAR_COLORS.length]}" aria-hidden="true">${esc(initials)}</span>`;
}

// ── Navigation per role ──────────────────────────────────────────────────────
const NAV = {
    admin: [
        { section: 'admin_main_menu', label: 'Main Menu' },
        { id: 'dashboard', href: '/dashboard', icon: 'bi-grid-1x2', key: 'nav_dashboard_overview', label: 'Dashboard Overview' },
        { id: 'students', href: '/all-employees', icon: 'bi-people', key: 'nav_enrolled_students', label: 'Enrolled Students' },
        { id: 'teachers', href: '/teachers', icon: 'bi-person-workspace', key: 'nav_teachers', label: 'Teachers' },
        { section: 'nav_knowledge_base', label: 'Expert Knowledge Base' },
        { id: 'facts', href: '/manage-facts', icon: 'bi-patch-question', key: 'nav_manage_facts', label: 'Manage Facts' },
        { id: 'rules', href: '/manage-rules', icon: 'bi-diagram-3', key: 'nav_business_rules', label: 'Business Rules' },
        { id: 'questionnaires', href: '/questionnaires', icon: 'bi-ui-checks', key: 'nav_questionnaires', label: 'Questionnaires' },
    ],
    student: [
        { section: 'admin_main_menu', label: 'Main Menu' },
        { id: 'overview', href: '/account', icon: 'bi-house', key: 'nav_overview', label: 'Overview' },
        { id: 'assessment', href: '/assessment', icon: 'bi-ui-checks-grid', key: 'nav_assessment', label: 'Assessment' },
    ],
    teacher: [
        { section: 'admin_main_menu', label: 'Main Menu' },
        { id: 'teacher', href: '/teacher-dashboard', icon: 'bi-grid-1x2', key: 'nav_teacher_dashboard', label: 'Dashboard' },
    ],
};
const ROLE_LABEL = {
    admin: ['role_admin', 'Administrator'],
    student: ['role_student', 'Student / Candidate'],
    teacher: ['role_teacher', 'Teacher'],
};

let shellState = { role: null, account: null };

function initShell(opts) {
    const role = opts.role || 'student';
    shellState.role = role;
    document.body.classList.add('app');

    const links = NAV[role].map(item => item.section
        ? `<div class="sb-section" data-i18n="${item.section}">${esc(item.label)}</div>`
        : `<a class="sb-link${item.id === opts.active ? ' active' : ''}" href="${item.href}"${item.id === opts.active ? ' aria-current="page"' : ''}>
               <i class="bi ${item.icon}"></i><span data-i18n="${item.key}">${esc(item.label)}</span></a>`
    ).join('');

    document.getElementById('appSidebar').innerHTML = `
        <a class="sb-brand" href="${homeFor(role)}"><span class="brand-mark"><i class="bi bi-compass"></i></span><span data-i18n="brand_name">CareerCompass</span></a>
        <nav class="sb-nav" aria-label="Main">${links}</nav>
        <div class="sb-foot">
            <div class="sb-user">
                <span id="sbAvatar"><span class="avatar skeleton"></span></span>
                <div class="meta"><div class="name" id="sbName">&nbsp;</div><div class="role" data-i18n="${ROLE_LABEL[role][0]}">${esc(ROLE_LABEL[role][1])}</div></div>
                <button class="icon-btn" type="button" onclick="logout()" title="Log Out" aria-label="Log Out"><i class="bi bi-box-arrow-right"></i></button>
            </div>
        </div>`;

    document.getElementById('appTopbar').innerHTML = `
        <button class="icon-btn bordered sb-toggle" type="button" aria-label="Menu" onclick="document.body.classList.toggle('sb-open')"><i class="bi bi-list"></i></button>
        <div class="tb-title">
            <h1 ${opts.titleKey ? `data-i18n="${opts.titleKey}"` : ''}>${esc(opts.title || '')}</h1>
            ${opts.subtitle ? `<p ${opts.subtitleKey ? `data-i18n="${opts.subtitleKey}"` : ''}>${esc(opts.subtitle)}</p>` : ''}
        </div>
        <div class="tb-actions">
            <button class="theme-toggle-btn" type="button" onclick="toggleTheme()" aria-label="Toggle theme"><i class="bi bi-moon-stars-fill"></i></button>
            <div class="dropdown">
                <button class="lang-selector-btn dropdown-toggle" type="button" data-bs-toggle="dropdown" aria-label="Language"><i class="bi bi-translate"></i><span class="lang-btn-text">EN</span></button>
                <ul class="dropdown-menu dropdown-menu-end">
                    <li><button class="dropdown-item" type="button" data-lang-option="en" onclick="setLanguage('en')">English</button></li>
                    <li><button class="dropdown-item" type="button" data-lang-option="kh" onclick="setLanguage('kh')">ភាសាខ្មែរ</button></li>
                </ul>
            </div>
            <div class="dropdown ms-1">
                <button class="tb-user" type="button" data-bs-toggle="dropdown" aria-label="Account">
                    <span id="tbAvatar"><span class="avatar sm skeleton"></span></span><span class="name" id="tbName"></span><i class="bi bi-chevron-down small text-muted"></i>
                </button>
                <ul class="dropdown-menu dropdown-menu-end">
                    <li class="px-2 py-2"><div class="fw-semibold" id="tbMenuName"></div><div class="small text-muted" id="tbMenuEmail"></div></li>
                    <li><hr class="dropdown-divider"></li>
                    ${role === 'teacher' ? '' : `<li><button class="dropdown-item" type="button" onclick="openProfileEditor()"><i class="bi bi-person-gear"></i><span data-i18n="nav_edit_profile">Edit Profile</span></button></li>`}
                    <li><button class="dropdown-item text-danger" type="button" onclick="logout()"><i class="bi bi-box-arrow-right"></i><span data-i18n="nav_logout">Log Out</span></button></li>
                </ul>
            </div>
        </div>`;

    if (!document.querySelector('.sb-backdrop')) {
        const backdrop = document.createElement('div');
        backdrop.className = 'sb-backdrop';
        backdrop.addEventListener('click', () => document.body.classList.remove('sb-open'));
        document.body.appendChild(backdrop);
    }
    document.addEventListener('keydown', ev => { if (ev.key === 'Escape') document.body.classList.remove('sb-open'); });
}

function setShellUser(account) {
    shellState.account = account;
    const name = displayName(account);
    document.getElementById('sbAvatar').innerHTML = avatarHtml(account);
    document.getElementById('tbAvatar').innerHTML = avatarHtml(account, 'sm');
    document.getElementById('sbName').textContent = name;
    document.getElementById('tbName').textContent = name;
    document.getElementById('tbMenuName').textContent = name;
    document.getElementById('tbMenuEmail').textContent = account.email || '';
}

/**
 * Draw the shell, check the session and role, and fill in the account details.
 * Returns the auth object ({role, user|teacher}) or null if a redirect started.
 */
async function startPage(opts) {
    initShell(opts);
    const auth = await requireAuth(opts.role);
    if (!auth) return null;
    setShellUser(auth.user || auth.teacher);
    return auth;
}

// ── Toasts ───────────────────────────────────────────────────────────────────
function toast(message, type) {
    const kind = type || 'info';
    let stack = document.querySelector('.toast-stack');
    if (!stack) {
        stack = document.createElement('div');
        stack.className = 'toast-stack';
        stack.setAttribute('aria-live', 'polite');
        document.body.appendChild(stack);
    }
    const icon = { success: 'bi-check-circle-fill', danger: 'bi-exclamation-octagon-fill', info: 'bi-info-circle-fill' }[kind] || 'bi-info-circle-fill';
    const el = document.createElement('div');
    el.className = 'app-toast ' + kind;
    el.setAttribute('role', kind === 'danger' ? 'alert' : 'status');
    el.innerHTML = `<i class="bi ${icon}"></i><div>${esc(message)}</div>`;
    stack.appendChild(el);
    setTimeout(() => el.remove(), kind === 'danger' ? 6000 : 3500);
}

// ── Confirm dialog (returns a Promise<boolean>) ──────────────────────────────
function confirmDialog({ title, message, confirmLabel, danger }) {
    return new Promise(resolve => {
        const wrap = document.createElement('div');
        wrap.className = 'modal fade';
        wrap.tabIndex = -1;
        wrap.innerHTML = `
            <div class="modal-dialog modal-dialog-centered modal-sm">
                <div class="modal-content">
                    <div class="modal-body">
                        <h5 class="modal-title mb-2">${esc(title)}</h5>
                        <p class="text-muted mb-0 small">${esc(message || '')}</p>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-soft" data-bs-dismiss="modal">${esc(t('btn_cancel', 'Cancel'))}</button>
                        <button type="button" class="btn ${danger ? 'btn-danger' : 'btn-primary'}" data-ok>${esc(confirmLabel || 'OK')}</button>
                    </div>
                </div>
            </div>`;
        document.body.appendChild(wrap);
        const modal = new bootstrap.Modal(wrap);
        let answer = false;
        wrap.querySelector('[data-ok]').addEventListener('click', () => { answer = true; modal.hide(); });
        wrap.addEventListener('hidden.bs.modal', () => { modal.dispose(); wrap.remove(); resolve(answer); });
        modal.show();
    });
}

/** Show a message inside a form (pass '' to clear). */
function formAlert(containerId, message, type) {
    const box = document.getElementById(containerId);
    if (!box) return;
    box.innerHTML = message
        ? `<div class="alert alert-${type || 'danger'} mb-3" role="alert"><i class="bi ${type === 'success' ? 'bi-check-circle-fill' : 'bi-exclamation-triangle-fill'}"></i><div>${esc(message)}</div></div>`
        : '';
}

/** Disable a button and show a spinner while an async action runs. */
async function withBusy(button, action) {
    if (!button) return action();
    const original = button.innerHTML;
    button.disabled = true;
    button.innerHTML = '<span class="spinner-border spinner-border-sm" aria-hidden="true"></span>' + original;
    try {
        return await action();
    } finally {
        button.disabled = false;
        button.innerHTML = original;
    }
}

// ── Profile editor (students and admins) ─────────────────────────────────────
function openProfileEditor() {
    const u = shellState.account;
    if (!u || shellState.role === 'teacher') return;

    let wrap = document.getElementById('profileEditor');
    if (!wrap) {
        wrap = document.createElement('div');
        wrap.className = 'modal fade';
        wrap.id = 'profileEditor';
        wrap.tabIndex = -1;
        wrap.innerHTML = `
            <div class="modal-dialog modal-dialog-centered">
                <form class="modal-content" id="profileEditorForm" novalidate>
                    <div class="modal-header">
                        <h5 class="modal-title" data-i18n="btn_edit_profile">Edit Profile</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <div id="profileEditorAlert"></div>
                        <div class="d-flex align-items-center gap-3 mb-3">
                            <span id="peAvatar"></span>
                            <div>
                                <label class="btn btn-soft btn-sm mb-1" for="pePhoto"><i class="bi bi-camera"></i><span data-i18n="btn_upload_photo">Upload New Photo</span></label>
                                <input type="file" id="pePhoto" accept="image/png,image/jpeg,image/gif,image/webp" hidden>
                                <div class="form-text" data-i18n="photo_hint">PNG, JPG, GIF or WebP, up to 5 MB.</div>
                            </div>
                        </div>
                        <div class="row g-3">
                            <div class="col-sm-6"><label class="form-label" for="peFirst" data-i18n="label_first_name">First Name</label><input class="form-control" id="peFirst" maxlength="80" autocomplete="given-name"></div>
                            <div class="col-sm-6"><label class="form-label" for="peLast" data-i18n="label_last_name">Last Name</label><input class="form-control" id="peLast" maxlength="80" autocomplete="family-name"></div>
                            <div class="col-12"><label class="form-label" for="peEmail" data-i18n="info_email">Email Address</label><input type="email" class="form-control" id="peEmail" maxlength="120" autocomplete="email" required></div>
                            <div class="col-12"><label class="form-label" for="pePhone" data-i18n="info_phone">Phone Number</label><input class="form-control" id="pePhone" maxlength="20" autocomplete="tel"></div>
                            <div class="col-12"><label class="form-label" for="pePassword" data-i18n="label_new_password">New Password (leave blank to keep current)</label><input type="password" class="form-control" id="pePassword" minlength="8" autocomplete="new-password"></div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-soft" data-bs-dismiss="modal" data-i18n="btn_cancel">Cancel</button>
                        <button type="submit" class="btn btn-primary" id="peSave"><span data-i18n="btn_save_changes">Save Changes</span></button>
                    </div>
                </form>
            </div>`;
        document.body.appendChild(wrap);

        wrap.querySelector('#pePhoto').addEventListener('change', ev => {
            const file = ev.target.files[0];
            if (!file) return;
            if (file.size > 5 * 1024 * 1024) {
                ev.target.value = '';
                formAlert('profileEditorAlert', t('photo_too_large', 'That photo is larger than 5 MB. Please choose a smaller one.'));
                return;
            }
            formAlert('profileEditorAlert', '');
            document.getElementById('peAvatar').innerHTML = `<img class="avatar lg" src="${URL.createObjectURL(file)}" alt="">`;
        });

        wrap.querySelector('#profileEditorForm').addEventListener('submit', async ev => {
            ev.preventDefault();
            const password = document.getElementById('pePassword').value;
            if (password && password.length < 8) {
                formAlert('profileEditorAlert', t('password_min', 'Password must be at least 8 characters.'));
                return;
            }
            const form = new FormData();
            form.append('first_name', document.getElementById('peFirst').value.trim());
            form.append('last_name', document.getElementById('peLast').value.trim());
            form.append('email', document.getElementById('peEmail').value.trim());
            form.append('phone', document.getElementById('pePhone').value.trim());
            if (password) form.append('password', password);
            const photo = document.getElementById('pePhoto').files[0];
            if (photo) form.append('profile_image', photo);

            await withBusy(document.getElementById('peSave'), async () => {
                try {
                    const { ok, data } = await apiJson('/api/profile', { method: 'POST', body: form });
                    if (ok && data.success) {
                        setShellUser(data.user);
                        bootstrap.Modal.getInstance(wrap).hide();
                        toast(t('toast_profile_saved', 'Profile updated.'), 'success');
                        window.dispatchEvent(new CustomEvent('profileUpdated', { detail: data.user }));
                    } else {
                        formAlert('profileEditorAlert', apiError(data, 'Could not save your profile.'));
                    }
                } catch (e) {
                    formAlert('profileEditorAlert', t('error_connection', 'Could not reach the server. Please try again.'));
                }
            });
        });
    }

    formAlert('profileEditorAlert', '');
    document.getElementById('peAvatar').innerHTML = avatarHtml(u, 'lg');
    document.getElementById('peFirst').value = u.first_name || '';
    document.getElementById('peLast').value = u.last_name || '';
    document.getElementById('peEmail').value = u.email || '';
    document.getElementById('pePhone').value = u.phone || '';
    document.getElementById('pePassword').value = '';
    document.getElementById('pePhoto').value = '';
    refreshI18n(wrap);
    bootstrap.Modal.getOrCreateInstance(wrap).show();
}
