/**
 * students.js — Helpers shared by the admin pages that list or manage students.
 * Needs api.js and layout.js.
 */

/** Avatar + name + email table cell. */
function studentCell(u) {
    return `<div class="cell-user">${avatarHtml(u)}<div class="who">
        <div class="name">${esc(displayName(u))}</div><div class="sub">${esc(u.email)}</div></div></div>`;
}

/** Assessment status chip. */
function statusChip(u) {
    return u.assessment_completed
        ? `<span class="chip chip-success dot">${esc(t('badge_completed', 'Completed'))}</span>`
        : `<span class="chip chip-warning dot">${esc(t('badge_pending', 'Pending'))}</span>`;
}

/** Recommended career, or a muted placeholder when the student has no result yet. */
function careerCell(u) {
    return u.recommended_career
        ? `<span class="fw-semibold">${esc(trCareer(u.recommended_career))}</span>`
        : `<span class="text-muted">${esc(t('not_evaluated', 'Not Evaluated'))}</span>`;
}

/** Create a student account and show the one-time temporary password in the form. */
async function createStudent(emailId, usernameId, alertId, button, onCreated) {
    const emailInput = document.getElementById(emailId);
    const usernameInput = document.getElementById(usernameId);
    const email = emailInput.value.trim();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
        formAlert(alertId, t('error_email', 'Enter a valid email address.'));
        emailInput.focus();
        return;
    }
    await withBusy(button, async () => {
        try {
            const { ok, data } = await apiJson('/api/admin/create-student', {
                method: 'POST',
                body: JSON.stringify({ email, username: usernameInput.value.trim() })
            });
            if (ok && data.success) {
                // The password is shown once only, so the dialog stays open.
                document.getElementById(alertId).innerHTML = `
                    <div class="alert alert-success mb-3" role="status"><i class="bi bi-check-circle-fill"></i><div>
                        <div><strong>${esc(data.user.username)}</strong> ${esc(t('student_created', 'was created.'))}</div>
                        <div class="mt-1">${esc(t('temp_password_label', 'Temporary password:'))} <code class="user-select-all">${esc(data.temp_password)}</code>
                            <button type="button" class="btn btn-soft btn-sm ms-1" data-copy><i class="bi bi-clipboard"></i>${esc(t('btn_copy', 'Copy'))}</button></div>
                        <div class="small mt-1">${esc(t('temp_password_note', 'Copy it now. It will not be shown again.'))}</div>
                    </div></div>`;
                document.querySelector(`#${alertId} [data-copy]`).addEventListener('click', async ev => {
                    try {
                        await navigator.clipboard.writeText(data.temp_password);
                        toast(t('toast_copied', 'Copied to clipboard.'), 'success');
                    } catch (e) {
                        toast(t('toast_copy_failed', 'Could not copy. Select the password and copy it manually.'), 'danger');
                    }
                    ev.preventDefault();
                });
                emailInput.value = '';
                usernameInput.value = '';
                if (onCreated) onCreated();
            } else {
                formAlert(alertId, apiError(data, 'Could not create the student.'));
            }
        } catch (e) {
            formAlert(alertId, t('error_connection', 'Could not reach the server. Please try again.'));
        }
    });
}

/** Ask for confirmation, then delete a student and all their records. */
async function deleteStudent(u, onDeleted) {
    const confirmed = await confirmDialog({
        title: `${t('confirm_delete_student', 'Are you sure you want to delete student')} "${displayName(u)}"?`,
        message: t('delete_warning', 'All associated activities and records will be permanently removed.'),
        confirmLabel: t('btn_delete', 'Delete'),
        danger: true
    });
    if (!confirmed) return;
    try {
        const { ok, data } = await apiJson(`/api/users/${u.id}`, { method: 'DELETE' });
        if (ok && data.success) {
            toast(t('toast_student_deleted', 'Student deleted.'), 'success');
            if (onDeleted) onDeleted();
        } else {
            toast(apiError(data, 'Could not delete the student.'), 'danger');
        }
    } catch (e) {
        toast(t('error_connection', 'Could not reach the server. Please try again.'), 'danger');
    }
}

/** Download the activity log as a CSV file (fetched with the session cookie). */
async function exportActivities(button) {
    await withBusy(button, async () => {
        try {
            const res = await apiFetch('/api/admin/export-activities');
            if (!res.ok) throw new Error('export failed');
            const url = URL.createObjectURL(await res.blob());
            const link = document.createElement('a');
            link.href = url;
            link.download = `activities_${new Date().toISOString().slice(0, 10)}.csv`;
            document.body.appendChild(link);
            link.click();
            link.remove();
            URL.revokeObjectURL(url);
        } catch (e) {
            toast(t('error_export', 'Could not export the activity log.'), 'danger');
        }
    });
}
