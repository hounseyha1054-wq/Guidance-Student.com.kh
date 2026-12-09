/**
 * career-card.js — Renders a recommended career with its description, salary,
 * education and skills. Used by the student portal and the assessment result.
 * Needs api.js (esc) and layout.js (t, trCareer, trCategory).
 *
 * title:  the recommended career name (always shown)
 * career: the matching record from /api/careers, or null if there is none
 */
function careerCardHtml(title, career, opts) {
    const primary = !!(opts && opts.primary);
    const label = primary ? t('top_career_match', 'TOP CAREER MATCH') : t('kpi_secondary_path', 'Secondary Path');
    const facts = [];
    if (career && career.min_salary && career.max_salary) {
        facts.push(`<div class="career-fact"><div class="k">${esc(t('estimated_salary', 'ESTIMATED SALARY RANGE'))}</div>
            <div class="v">$${Number(career.min_salary).toLocaleString('en-US')} – $${Number(career.max_salary).toLocaleString('en-US')} <span class="fw-normal text-muted small">${esc(t('per_year', '/ year'))}</span></div>
            <div class="text-muted small mt-1">≈ $${Math.round(career.min_salary / 12).toLocaleString('en-US')} – $${Math.round(career.max_salary / 12).toLocaleString('en-US')} ${esc(t('per_month', '/ month'))} · ${esc(t('salary_note_kh', 'Typical pay in Cambodia'))}</div></div>`);
    }
    if (primary && career && career.education_requirements) {
        facts.push(`<div class="career-fact"><div class="k">${esc(t('education_label', 'Education'))}</div><div class="v fw-semibold" style="font-size:.875rem;">${esc(career.education_requirements)}</div></div>`);
    }
    const skills = primary && career && career.required_skills
        ? career.required_skills.split(',').map(s => s.trim()).filter(Boolean)
        : [];

    return `
        <div class="career-card${primary ? ' primary' : ''}">
            <span class="chip ${primary ? 'chip-brand' : ''}">${esc(label)}</span>
            ${career && career.category ? `<span class="chip ms-1">${esc(trCategory(career.category))}</span>` : ''}
            <h4>${esc(trCareer(title))}</h4>
            ${career && career.description ? `<p>${esc(career.description)}</p>` : ''}
            ${facts.length ? `<div class="career-facts">${facts.join('')}</div>` : ''}
            ${skills.length ? `<div class="mt-3"><div class="career-fact" style="background:transparent;border:0;padding:0;"><div class="k">${esc(t('recommended_skills', 'RECOMMENDED KEY SKILLS:'))}</div></div>
                <div class="skill-tags">${skills.map(s => `<span class="chip"><i class="bi bi-check2"></i>${esc(s)}</span>`).join('')}</div></div>` : ''}
        </div>`;
}
