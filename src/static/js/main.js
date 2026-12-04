/* Personal website behaviour: progressive enhancement only.
 * - adds the 'js' class to <html> (menu collapses only when JS works)
 * - theme toggle (localStorage 'theme', default = OS preference)
 * - remembers the language choice (localStorage 'lang') and root redirect
 * - collapsible mobile menu
 * - contact form validation + mailto composition
 * No text is hard-coded here: all messages come from data-* attributes.
 * User input is only ever written with textContent / value, never innerHTML.
 */
(function () {
  "use strict";

  var root = document.documentElement;
  root.classList.add("js");

  function storageGet(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return null; }
  }
  function storageSet(key, value) {
    try { window.localStorage.setItem(key, value); } catch (e) { /* storage blocked: ignore */ }
  }

  /* ---------- Theme (applied immediately to avoid a flash) ---------- */
  var savedTheme = storageGet("theme");
  if (savedTheme === "light" || savedTheme === "dark") {
    root.setAttribute("data-theme", savedTheme);
  }

  function currentTheme() {
    var t = root.getAttribute("data-theme");
    if (t === "light" || t === "dark") return t;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  /* ---------- Root language chooser redirect ---------- */
  if (root.getAttribute("data-page") === "root") {
    var available = (root.getAttribute("data-langs") || "").split(",").filter(Boolean);
    var target = null;
    var saved = storageGet("lang");
    if (saved && available.indexOf(saved) !== -1) {
      target = saved;
    } else {
      var prefs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
      for (var i = 0; i < prefs.length && !target; i++) {
        var base = String(prefs[i] || "").toLowerCase().split("-")[0];
        if (available.indexOf(base) !== -1) target = base;
      }
    }
    if (!target) {
      var def = root.getAttribute("data-default-lang");
      target = available.indexOf(def) !== -1 ? def : available[0];
    }
    if (target) {
      window.location.replace(target + "/index.html");
    }
  }

  function updateThemeButton(btn) {
    var theme = currentTheme();
    var next = theme === "dark" ? "light" : "dark";
    btn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    var text = btn.querySelector(".theme-toggle__text");
    if (text) text.textContent = btn.getAttribute("data-label-" + next) || "";
    btn.setAttribute("data-next", next);
  }

  function initTheme() {
    var btn = document.querySelector(".theme-toggle");
    if (!btn) return;
    updateThemeButton(btn);
    btn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      storageSet("theme", next);
      updateThemeButton(btn);
    });
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      var onChange = function () { updateThemeButton(btn); };
      if (mq.addEventListener) mq.addEventListener("change", onChange);
      else if (mq.addListener) mq.addListener(onChange);
    }
  }

  /* ---------- Language memory ---------- */
  function initLanguageLinks() {
    var links = document.querySelectorAll("[data-set-lang]");
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener("click", function () {
        storageSet("lang", this.getAttribute("data-set-lang"));
      });
    }
  }

  /* ---------- Mobile menu ---------- */
  function initMenu() {
    var btn = document.querySelector(".menu-toggle");
    var nav = document.getElementById("site-nav");
    if (!btn || !nav) return;
    var label = btn.querySelector(".menu-toggle__label");

    function setOpen(open) {
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      nav.classList.toggle("is-open", open);
      if (label) label.textContent = btn.getAttribute(open ? "data-label-close" : "data-label-open") || "";
    }
    btn.addEventListener("click", function () {
      setOpen(btn.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if ((e.key === "Escape" || e.key === "Esc") && btn.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        btn.focus();
      }
    });
  }

  /* ---------- Contact form ---------- */
  var EMAIL_RE = /^[^\s@]+@[^\s@.]+(\.[^\s@.]+)+$/;

  function initForm() {
    var form = document.getElementById("contact-form");
    if (!form) return;
    var status = document.getElementById("form-status");
    var fields = ["name", "email", "subject", "message"];

    function msg(key) { return form.getAttribute("data-msg-" + key) || ""; }

    function validateField(el) {
      var value = el.value.trim();
      var min = parseInt(el.getAttribute("data-min"), 10) || 0;
      var max = parseInt(el.getAttribute("data-max"), 10) || 0;
      if (el.required && value === "") return msg("required");
      if (value === "") return "";
      if (max && value.length > max) return msg("too-long");
      if (el.name === "email" && !EMAIL_RE.test(value)) return msg("email-invalid");
      if (min && value.length < min) {
        return el.name === "name" ? msg("name-short") : msg("message-short");
      }
      return "";
    }

    function showError(el, text) {
      var box = document.getElementById(el.id + "-error");
      if (box) box.textContent = text;
      if (text) el.setAttribute("aria-invalid", "true");
      else el.removeAttribute("aria-invalid");
    }

    for (var i = 0; i < fields.length; i++) {
      var el = form.elements[fields[i]];
      if (!el) continue;
      el.addEventListener("input", function () {
        if (this.getAttribute("aria-invalid") === "true") showError(this, validateField(this));
      });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var firstInvalid = null;
      for (var i = 0; i < fields.length; i++) {
        var el = form.elements[fields[i]];
        if (!el) continue;
        var error = validateField(el);
        showError(el, error);
        if (error && !firstInvalid) firstInvalid = el;
      }
      if (firstInvalid) {
        if (status) status.textContent = msg("summary");
        firstInvalid.focus();
        return;
      }

      var address = form.getAttribute("data-mailto") || "";
      if (!address) return;
      var name = form.elements.name.value.trim();
      var email = form.elements.email.value.trim();
      var subject = form.elements.subject ? form.elements.subject.value.trim() : "";
      var message = form.elements.message.value.trim();
      var prefix = form.getAttribute("data-subject-prefix") || "";
      var fullSubject = prefix + ": " + (subject || name);
      var body = message + "\n\n— " + name + " <" + email + ">";

      if (status) status.textContent = msg("success");
      window.location.href = "mailto:" + encodeURIComponent(address).replace(/%40/g, "@") +
        "?subject=" + encodeURIComponent(fullSubject) +
        "&body=" + encodeURIComponent(body);
    });
  }

  function init() {
    initTheme();
    initLanguageLinks();
    initMenu();
    initForm();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
