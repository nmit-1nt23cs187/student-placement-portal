/* =====================================================================
   static/js/main.js
   Student Placement Portal — Frontend JavaScript
   =====================================================================
   What this file does:
   1. Client-side form validation (instant feedback before submitting,
      mirroring — but NOT replacing — the server-side checks in
      utils/validators.py).
   2. Live job search using the Fetch API against /api/jobs, so the
      results update without a full page reload.
   3. A confirmation step before destructive actions (delete job /
      student / company), since these cannot be undone.

   Important concept: client-side validation is a UX convenience only.
   The Flask backend re-validates everything independently, because
   anyone can open browser DevTools and submit a request that skips
   this JavaScript entirely.
   ===================================================================== */

document.addEventListener("DOMContentLoaded", function () {
  initFormValidation();
  initLiveJobSearch();
  initConfirmDelete();
});

/* ---------------------------------------------------------------------
   1. Generic form validation
   Looks for any <form data-validate> on the page and attaches checks
   based on each input's `data-rule` attribute.
   --------------------------------------------------------------------- */
function initFormValidation() {
  const forms = document.querySelectorAll("form[data-validate]");

  forms.forEach((form) => {
    form.addEventListener("submit", function (event) {
      let isValid = true;

      form.querySelectorAll("[data-rule]").forEach((field) => {
        const rule = field.getAttribute("data-rule");
        const errorEl = field.parentElement.querySelector(".field-error");
        const value = field.value.trim();
        let fieldValid = true;

        switch (rule) {
          case "required":
            fieldValid = value.length > 0;
            break;
          case "email":
            fieldValid = /^[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}$/.test(value);
            break;
          case "password":
            fieldValid = value.length >= 6;
            break;
          case "phone":
            fieldValid = value === "" || /^[6-9]\d{9}$/.test(value);
            break;
          case "cgpa":
            fieldValid = value !== "" && parseFloat(value) >= 0 && parseFloat(value) <= 10;
            break;
          default:
            fieldValid = true;
        }

        if (!fieldValid) {
          isValid = false;
          field.style.borderColor = "var(--danger)";
          if (errorEl) errorEl.style.display = "block";
        } else {
          field.style.borderColor = "var(--border)";
          if (errorEl) errorEl.style.display = "none";
        }
      });

      if (!isValid) {
        event.preventDefault(); // stop the form from submitting to the server
      }
    });

    // Clear the red border as soon as the user starts fixing a field.
    form.querySelectorAll("[data-rule]").forEach((field) => {
      field.addEventListener("input", function () {
        field.style.borderColor = "var(--border)";
        const errorEl = field.parentElement.querySelector(".field-error");
        if (errorEl) errorEl.style.display = "none";
      });
    });
  });
}

/* ---------------------------------------------------------------------
   2. Live job search
   On the student "Browse Jobs" page, typing in the search box calls
   GET /api/jobs?q=<term> and re-renders the job cards — no full page
   reload, which is the same pattern a React/Vue app would use, just
   implemented with plain JS + the Fetch API.
   --------------------------------------------------------------------- */
function initLiveJobSearch() {
  const searchInput = document.getElementById("job-search-input");
  const resultsContainer = document.getElementById("job-results");
  if (!searchInput || !resultsContainer) return; // not on this page

  let debounceTimer = null;

  searchInput.addEventListener("input", function () {
    clearTimeout(debounceTimer);
    // Debounce: wait 350ms after the user stops typing before calling
    // the API, so we don't fire a request on every single keystroke.
    debounceTimer = setTimeout(() => {
      fetchAndRenderJobs(searchInput.value.trim());
    }, 350);
  });
}

function fetchAndRenderJobs(keyword) {
  const resultsContainer = document.getElementById("job-results");
  const appliedIds = window.appliedJobIds || [];

  fetch(`/api/jobs?q=${encodeURIComponent(keyword)}`)
    .then((response) => response.json())
    .then((payload) => {
      if (!payload.success) {
        resultsContainer.innerHTML = `<div class="empty-state"><p>${payload.message}</p></div>`;
        return;
      }

      const jobs = payload.data;
      if (jobs.length === 0) {
        resultsContainer.innerHTML = `
          <div class="empty-state">
            <h3>No jobs match "${escapeHtml(keyword)}"</h3>
            <p>Try a different keyword, location, or company name.</p>
          </div>`;
        return;
      }

      resultsContainer.innerHTML = jobs.map((job) => renderJobCard(job, appliedIds)).join("");
    })
    .catch(() => {
      resultsContainer.innerHTML = `<div class="empty-state"><p>Could not load jobs right now. Please try again.</p></div>`;
    });
}

function renderJobCard(job, appliedIds) {
  const alreadyApplied = appliedIds.includes(job.job_id);
  const hasResume = window.hasResume || false;
  const analyzeButton = hasResume
    ? `<a href="/student/jobs/${job.job_id}/analyze" class="btn btn-outline btn-sm">Analyze Resume Match</a>`
    : `<a href="/student/dashboard" class="btn btn-outline btn-sm" title="Upload a resume on your dashboard first">Upload Resume to Analyze</a>`;
  return `
    <div class="job-card">
      <div class="job-title">${escapeHtml(job.title)}</div>
      <div class="job-company">${escapeHtml(job.company_name)}</div>
      <div class="job-meta">
        <span class="tag">${escapeHtml(job.location || "Remote")}</span>
        <span class="tag">${escapeHtml(job.job_type)}</span>
        <span class="tag">${escapeHtml(job.salary || "Not disclosed")}</span>
        <span class="tag">Min CGPA ${job.min_cgpa}</span>
      </div>
      <p>${escapeHtml((job.description || "").slice(0, 120))}${job.description.length > 120 ? "…" : ""}</p>
      <div class="job-actions">
        <form method="POST" action="/student/jobs/${job.job_id}/apply">
          <button class="btn btn-primary btn-sm" type="submit" ${alreadyApplied ? "disabled" : ""}>
            ${alreadyApplied ? "Applied" : "Apply Now"}
          </button>
        </form>
        ${analyzeButton}
      </div>
    </div>
  `;
}

/* Basic HTML-escaping to avoid accidentally injecting raw HTML/JS from
   data that originated in the database (defensive coding habit). */
function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/* ---------------------------------------------------------------------
   3. Confirm before destructive actions
   Any <form data-confirm="message"> will show a browser confirm()
   dialog before submitting — used for "Delete job", "Remove student",
   etc. across the company and admin dashboards.
   --------------------------------------------------------------------- */
function initConfirmDelete() {
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", function (event) {
      const message = form.getAttribute("data-confirm");
      if (!window.confirm(message)) {
        event.preventDefault();
      }
    });
  });
}
