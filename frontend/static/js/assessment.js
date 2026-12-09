/**
 * assessment.js — The student career assessment.
 *
 * The browser only collects yes/no answers. Scoring happens on the server
 * (POST /api/submit-assessment), which applies the facts and rules of the
 * knowledge base, saves the result and returns it.
 * Needs api.js, layout.js and career-card.js.
 */
const Assessment = (() => {
    let questions = [];
    let answers = {};        // fact_id -> 'yes' | 'no'
    let index = 0;
    let view = 'loading';    // loading | quiz | result | empty | error
    let result = null;
    let submitting = false;
    let advanceTimer = null;

    const stage = () => document.getElementById('stage');
    const questionText = q => (currentLang() === 'kh' ? (q.question_kh || q.question_en) : q.question_en) || q.question;
    const answeredCount = () => questions.filter(q => answers[q.fact_id]).length;

    function message(icon, title, text, actionHtml) {
        stage().innerHTML = `<div class="quiz"><div class="q-card"><div class="empty">
            <div class="ico"><i class="bi ${icon}"></i></div><h4>${esc(title)}</h4><p>${esc(text)}</p>${actionHtml || ''}</div></div></div>`;
    }

    function renderQuiz() {
        const q = questions[index];
        const total = questions.length;
        const done = answeredCount();
        const chosen = answers[q.fact_id];
        const last = index === total - 1;
        const percent = Math.round(100 * done / total);

        stage().innerHTML = `
            <div class="quiz">
                <div class="quiz-progress">
                    <span>${esc(t('question_of', 'Question'))} <span class="tabular">${index + 1}</span> ${esc(t('of_total', 'of'))} <span class="tabular">${total}</span></span>
                    <span class="tabular">${percent}% ${esc(t('complete_percent', 'Complete'))}</span>
                </div>
                <div class="meter" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${percent}"><span style="width:${percent}%"></span></div>

                <div class="q-card">
                    <span class="chip chip-brand">${esc(trCategory(q.category))}</span>
                    <h2 class="q-text" id="qText">${esc(questionText(q))}</h2>
                    <div class="choices" role="radiogroup" aria-labelledby="qText">
                        <button type="button" class="choice yes${chosen === 'yes' ? ' selected' : ''}" role="radio" aria-checked="${chosen === 'yes'}" data-answer="yes">
                            <span class="mark"><i class="bi bi-check-lg"></i></span><span>${esc(t('option_yes', 'Yes'))}</span>
                        </button>
                        <button type="button" class="choice no${chosen === 'no' ? ' selected' : ''}" role="radio" aria-checked="${chosen === 'no'}" data-answer="no">
                            <span class="mark"><i class="bi bi-x-lg"></i></span><span>${esc(t('option_no', 'No'))}</span>
                        </button>
                    </div>
                    <div id="quizAlert" class="mt-3"></div>
                    <div class="quiz-nav">
                        <button type="button" class="btn btn-soft" data-nav="prev" ${index === 0 ? 'disabled' : ''}><i class="bi bi-arrow-left"></i>${esc(t('btn_previous', 'Previous'))}</button>
                        ${last
                            ? `<button type="button" class="btn btn-primary btn-lg" data-nav="submit" ${done === total ? '' : 'disabled'}><i class="bi bi-check2-circle"></i>${esc(t('btn_submit_assessment', 'Submit Assessment'))}</button>`
                            : `<button type="button" class="btn btn-primary" data-nav="next" ${chosen ? '' : 'disabled'}>${esc(t('btn_next', 'Next'))}<i class="bi bi-arrow-right"></i></button>`}
                    </div>
                </div>
                <p class="quiz-hint d-none d-md-block">${esc(t('quiz_keys_hint', 'Tip: press'))} <kbd>Y</kbd> / <kbd>N</kbd> ${esc(t('quiz_keys_hint_2', 'to answer and'))} <kbd>←</kbd> <kbd>→</kbd> ${esc(t('quiz_keys_hint_3', 'to move.'))}</p>
            </div>`;
    }

    function renderResult() {
        const r = result;
        stage().innerHTML = `
            <div class="page-head">
                <div><h2>${esc(t('results_title', 'Your Career Assessment Results'))}</h2><p>${esc(t('results_saved_note', 'Your result is saved to your portal. You can retake the assessment at any time.'))}</p></div>
                <div class="actions no-print">
                    <button class="btn btn-soft" type="button" onclick="window.print()"><i class="bi bi-printer"></i>${esc(t('print_report', 'Print / Save Report'))}</button>
                    <button class="btn btn-soft" type="button" data-nav="retake"><i class="bi bi-arrow-repeat"></i>${esc(t('btn_retake_assessment', 'Retake Assessment'))}</button>
                    <a class="btn btn-primary" href="/account">${esc(t('btn_go_portal', 'Go to my portal'))}<i class="bi bi-arrow-right"></i></a>
                </div>
            </div>
            <div class="row g-3">
                <div class="col-lg-8">
                    ${careerCardHtml(r.primary_career, r.career, { primary: true })}
                    ${r.secondary_career ? '<div class="mt-3">' + careerCardHtml(r.secondary_career, r.secondary, { primary: false }) + '</div>' : ''}
                </div>
                <div class="col-lg-4">
                    <section class="panel mb-3">
                        <div class="panel-body d-flex align-items-center gap-3">
                            <div class="result-ring" style="--p:${r.confidence};"><span>${r.confidence}</span><small>%</small></div>
                            <div>
                                <div class="fw-bold">${esc(t('kpi_confidence_score', 'Confidence Score'))}</div>
                                <div class="text-muted small">${esc(t('confidence_explainer', 'Share of “Yes” answers in your strongest field:'))} ${esc(trCategory(r.primary_category))}</div>
                            </div>
                        </div>
                    </section>
                    <section class="panel">
                        <div class="panel-head"><h3>${esc(t('top_interest_areas', 'Your Top Interest Areas:'))}</h3></div>
                        <div class="panel-body">
                            ${r.category_scores.map(c => `
                                <div class="bar-row">
                                    <div class="lbl">${esc(trCategory(c.category))}</div>
                                    <div class="val">${c.yes} / ${c.total} · ${c.percent}%</div>
                                    <div class="meter thin"><span style="width:${c.percent}%"></span></div>
                                </div>`).join('')}
                        </div>
                    </section>
                </div>
            </div>`;
    }

    function render() {
        if (view === 'quiz') renderQuiz();
        else if (view === 'result') renderResult();
        else if (view === 'empty') {
            message('bi-ui-checks', t('no_questions_available', 'No Questions Available'),
                t('no_questions_sub', 'The assessment is currently being updated. Please check back later.'),
                `<a class="btn btn-primary" href="/account">${esc(t('btn_back_portal', 'Back to Portal'))}</a>`);
        } else if (view === 'error') {
            message('bi-exclamation-triangle', t('error_loading', 'Error loading questions.'),
                t('error_connection', 'Could not reach the server. Please try again.'),
                `<button class="btn btn-primary" type="button" data-nav="reload">${esc(t('btn_try_again', 'Try again'))}</button>`);
        }
    }

    function go(to) {
        clearTimeout(advanceTimer);
        index = Math.max(0, Math.min(questions.length - 1, to));
        render();
        const selected = stage().querySelector('.choice.selected') || stage().querySelector('.choice');
        if (selected) selected.focus({ preventScroll: true });
    }

    function choose(value) {
        if (view !== 'quiz' || submitting) return;
        answers[questions[index].fact_id] = value;
        render();
        // Move on by itself after a short pause, so the choice is visible first.
        if (index < questions.length - 1) {
            clearTimeout(advanceTimer);
            advanceTimer = setTimeout(() => go(index + 1), 320);
        } else {
            const submitBtn = stage().querySelector('[data-nav="submit"]');
            if (submitBtn && !submitBtn.disabled) submitBtn.focus({ preventScroll: true });
        }
    }

    async function submit() {
        if (submitting) return;
        const firstMissing = questions.findIndex(q => !answers[q.fact_id]);
        if (firstMissing !== -1) { go(firstMissing); formAlert('quizAlert', t('alert_select_answer', 'Please select an answer to proceed.')); return; }

        submitting = true;
        try {
            await withBusy(stage().querySelector('[data-nav="submit"]'), async () => {
                const { ok, status, data } = await apiJson('/api/submit-assessment', { method: 'POST', body: JSON.stringify({ answers }) });
                if (ok && data.success) {
                    result = data.result;
                    view = 'result';
                    setShellUser(data.user);
                    render();
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                } else if (status === 422) {
                    // Every answer was "No": nothing to recommend.
                    formAlert('quizAlert', t('error_all_no', 'You answered “No” to every question, so there is nothing to recommend yet. Change at least one answer to “Yes” and submit again.'));
                } else {
                    formAlert('quizAlert', apiError(data, 'Could not submit the assessment.'));
                }
            });
        } catch (e) {
            formAlert('quizAlert', t('error_connection', 'Could not reach the server. Please try again.'));
        } finally {
            submitting = false;
        }
    }

    async function load() {
        view = 'loading';
        try {
            const { ok, data } = await apiJson('/api/assessment-questions');
            if (!ok || !Array.isArray(data)) throw new Error('load failed');
            questions = data;
            answers = {};
            index = 0;
            result = null;
            view = questions.length ? 'quiz' : 'empty';
        } catch (e) {
            view = 'error';
        }
        render();
    }

    function start() {
        stage().addEventListener('click', ev => {
            const choice = ev.target.closest('[data-answer]');
            if (choice) { choose(choice.dataset.answer); return; }
            const nav = ev.target.closest('[data-nav]');
            if (!nav || nav.disabled) return;
            const action = nav.dataset.nav;
            if (action === 'prev') go(index - 1);
            if (action === 'next') go(index + 1);
            if (action === 'submit') submit();
            if (action === 'retake' || action === 'reload') load();
        });

        document.addEventListener('keydown', ev => {
            if (view !== 'quiz' || ev.ctrlKey || ev.metaKey || ev.altKey) return;
            if (ev.target.closest && ev.target.closest('input, textarea, select, .modal')) return;
            const key = ev.key.toLowerCase();
            if (key === 'y') choose('yes');
            else if (key === 'n') choose('no');
            else if (key === 'arrowleft' && index > 0) go(index - 1);
            else if (key === 'arrowright' && answers[questions[index].fact_id] && index < questions.length - 1) go(index + 1);
        });

        // Warn before leaving with a half-finished questionnaire.
        window.addEventListener('beforeunload', ev => {
            if (view === 'quiz' && answeredCount() > 0) { ev.preventDefault(); ev.returnValue = ''; }
        });
        window.addEventListener('languageChanged', render);
        load();
    }

    return { start };
})();
