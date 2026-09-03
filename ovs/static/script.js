/* =========================================================================
   ONLINE VOTING SYSTEM — script.js
   Handles: mobile nav, password visibility, image preview, candidate
   selection, vote confirmation modal, voter/candidate search-filter,
   basic client-side form validation, dashboard counters.
   ========================================================================= */

document.addEventListener("DOMContentLoaded", function () {

  /* ---------------- Mobile nav toggle ---------------- */
  var navToggle = document.getElementById("navToggle");
  var mainNav = document.getElementById("mainNav");
  if (navToggle && mainNav) {
    navToggle.addEventListener("click", function () {
      var open = mainNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* ---------------- Auto-dismiss flash messages ---------------- */
  document.querySelectorAll(".flash").forEach(function (el) {
    setTimeout(function () {
      el.style.transition = "opacity .4s ease";
      el.style.opacity = "0";
      setTimeout(function () { el.remove(); }, 400);
    }, 6000);
  });

  /* ---------------- Password visibility toggle ---------------- */
  document.querySelectorAll(".toggle-pw").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = document.getElementById(btn.dataset.target);
      if (!input) return;
      var isPw = input.type === "password";
      input.type = isPw ? "text" : "password";
      btn.textContent = isPw ? "Hide" : "Show";
    });
  });

  /* ---------------- Profile photo preview ---------------- */
  var photoInput = document.getElementById("profilePhotoInput");
  var photoPreview = document.getElementById("profilePhotoPreview");
  if (photoInput && photoPreview) {
    photoInput.addEventListener("change", function () {
      var file = photoInput.files && photoInput.files[0];
      if (!file) return;
      if (file.size > 3 * 1024 * 1024) {
        alert("Image is larger than 3 MB. Please choose a smaller file.");
        photoInput.value = "";
        return;
      }
      var reader = new FileReader();
      reader.onload = function (e) { photoPreview.src = e.target.result; };
      reader.readAsDataURL(file);
    });
  }

  /* ---------------- Registration form validation ---------------- */
  var regForm = document.getElementById("registerForm");
  if (regForm) {
    regForm.addEventListener("submit", function (e) {
      var pw = document.getElementById("password");
      var cpw = document.getElementById("confirm_password");
      if (pw && cpw && pw.value !== cpw.value) {
        e.preventDefault();
        alert("Password and Confirm Password do not match.");
        cpw.focus();
      }
    });
    var resetBtn = document.getElementById("resetFormBtn");
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        regForm.reset();
        if (photoPreview) photoPreview.src = photoPreview.dataset.default || "";
      });
    }
  }

  /* ---------------- Candidate selection on Vote page ---------------- */
  var voteCards = document.querySelectorAll(".vote-card");
  var submitVoteBtn = document.getElementById("submitVoteBtn");
  var selectedCandidateName = null;

  voteCards.forEach(function (card) {
    var radio = card.querySelector("input[type=radio]");
    card.addEventListener("click", function (e) {
      if (e.target.tagName !== "INPUT") radio.checked = true;
      voteCards.forEach(function (c) { c.classList.remove("selected"); });
      card.classList.add("selected");
      selectedCandidateName = card.dataset.candidateName;
      if (submitVoteBtn) submitVoteBtn.removeAttribute("disabled");
    });
  });

  /* ---------------- Vote confirmation modal ---------------- */
  var voteForm = document.getElementById("voteForm");
  var modalOverlay = document.getElementById("confirmModal");
  var modalCandidateName = document.getElementById("modalCandidateName");
  var modalCancel = document.getElementById("modalCancel");
  var modalConfirm = document.getElementById("modalConfirm");

  if (voteForm && modalOverlay) {
    voteForm.addEventListener("submit", function (e) {
      var checked = voteForm.querySelector("input[name=candidate_id]:checked");
      if (!checked) {
        e.preventDefault();
        alert("Please select a candidate before submitting your vote.");
        return;
      }
      e.preventDefault();
      modalCandidateName.textContent = selectedCandidateName || "your selected candidate";
      modalOverlay.classList.add("active");
    });

    if (modalCancel) {
      modalCancel.addEventListener("click", function () {
        modalOverlay.classList.remove("active");
      });
    }
    if (modalConfirm) {
      modalConfirm.addEventListener("click", function () {
        modalOverlay.classList.remove("active");
        voteForm.submit();
      });
    }
    modalOverlay.addEventListener("click", function (e) {
      if (e.target === modalOverlay) modalOverlay.classList.remove("active");
    });
  }

  /* ---------------- Voter search filter (admin voters table) ---------------- */
  var voterSearchInput = document.getElementById("voterTableSearch");
  if (voterSearchInput) {
    voterSearchInput.addEventListener("input", function () {
      var q = voterSearchInput.value.toLowerCase();
      document.querySelectorAll("#votersTableBody tr").forEach(function (row) {
        row.style.display = row.textContent.toLowerCase().indexOf(q) > -1 ? "" : "none";
      });
    });
  }

  /* ---------------- Candidate search filter (candidates page) ---------------- */
  var candidateSearchInput = document.getElementById("candidateSearch");
  if (candidateSearchInput) {
    candidateSearchInput.addEventListener("input", function () {
      var q = candidateSearchInput.value.toLowerCase();
      document.querySelectorAll(".candidate-grid-item").forEach(function (card) {
        card.style.display = card.textContent.toLowerCase().indexOf(q) > -1 ? "" : "none";
      });
    });
  }

  /* ---------------- Animate progress bars on results page ---------------- */
  document.querySelectorAll(".progress-fill").forEach(function (bar) {
    var target = bar.dataset.width || "0%";
    bar.style.width = "0%";
    requestAnimationFrame(function () {
      setTimeout(function () { bar.style.width = target; }, 80);
    });
  });

  /* ---------------- Animate dashboard stat counters ---------------- */
  document.querySelectorAll("[data-count]").forEach(function (el) {
    var target = parseInt(el.dataset.count, 10) || 0;
    var duration = 900;
    var start = null;
    function step(ts) {
      if (!start) start = ts;
      var progress = Math.min((ts - start) / duration, 1);
      el.textContent = Math.floor(progress * target).toLocaleString();
      if (progress < 1) requestAnimationFrame(step);
      else el.textContent = target.toLocaleString();
    }
    requestAnimationFrame(step);
  });

  /* ---------------- Admin: delete confirmation ---------------- */
  document.querySelectorAll(".confirm-delete").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!confirm("Are you sure you want to delete this item? This cannot be undone.")) {
        e.preventDefault();
      }
    });
  });

  /* ---------------- Admin: reset election confirmation ---------------- */
  document.querySelectorAll(".confirm-reset").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!confirm("This will erase all votes and reset voter status for this demo election. Continue?")) {
        e.preventDefault();
      }
    });
  });

  /* ---------------- Admin: edit candidate inline toggle ---------------- */
  document.querySelectorAll(".edit-candidate-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var id = btn.dataset.id;
      var row = document.getElementById("edit-row-" + id);
      if (row) row.style.display = row.style.display === "table-row" ? "none" : "table-row";
    });
  });

});
