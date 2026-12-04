/* Personal website behaviour: progressive enhancement only.
 * - adds the 'js' class to <html> (menu collapses only when JS works)
 * - theme action button (localStorage 'theme', default = OS preference)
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

  /* Action button: the visible text is the accessible name and names the
   * theme a click switches to ("Dark theme" while light is active). */
  function updateThemeButton(btn) {
    var next = currentTheme() === "dark" ? "light" : "dark";
    var text = btn.querySelector(".theme-toggle__text");
    if (text) text.textContent = btn.getAttribute("data-label-" + next) || "";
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

  /* ---------- Mobile menu (fixed name; only aria-expanded changes) ---------- */
  function initMenu() {
    var btn = document.querySelector(".menu-toggle");
    var nav = document.getElementById("site-nav");
    if (!btn || !nav) return;

    function setOpen(open) {
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      nav.classList.toggle("is-open", open);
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
  var MAX_MAILTO_LENGTH = 2000; /* longer mailto: URLs are truncated by some mail handlers */

  function initForm() {
    var form = document.getElementById("contact-form");
    if (!form) return;
    /* Without JS the browser's own required/type/minlength/maxlength checks
     * apply; with JS we validate ourselves and show localized messages. */
    form.noValidate = true;
    var status = document.getElementById("form-status");

    /* Every control that carries data-max is validated; limits and the
     * "too short" message come from its data-* attributes. The native
     * maxlength is lifted so pasted text is not cut off silently: the
     * localized "too long" error is shown instead. */
    var fields = [];
    for (var f = 0; f < form.elements.length; f++) {
      var control = form.elements[f];
      if (!control.hasAttribute("data-max")) continue;
      control.removeAttribute("maxlength");
      fields.push(control);
    }

    function msg(key) { return form.getAttribute("data-msg-" + key) || ""; }
    function setStatus(text) { if (status) status.textContent = text; }
    function value(name) {
      var el = form.elements[name];
      return el ? el.value.trim() : "";
    }

    function validateField(el) {
      var val = el.value.trim();
      var min = parseInt(el.getAttribute("data-min"), 10) || 0;
      var max = parseInt(el.getAttribute("data-max"), 10) || 0;
      if (el.required && val === "") return msg("required");
      if (val === "") return "";
      if (max && val.length > max) return msg("too-long");
      if (el.type === "email" && !EMAIL_RE.test(val)) return msg("email-invalid");
      if (min && val.length < min) return el.getAttribute("data-msg-short") || msg("required");
      return "";
    }

    function showError(el, text) {
      var box = document.getElementById(el.id + "-error");
      if (box) box.textContent = text;
      if (text) el.setAttribute("aria-invalid", "true");
      else el.removeAttribute("aria-invalid");
    }

    for (var i = 0; i < fields.length; i++) {
      fields[i].addEventListener("input", function () {
        if (this.getAttribute("aria-invalid") === "true") showError(this, validateField(this));
      });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var firstInvalid = null;
      for (var i = 0; i < fields.length; i++) {
        var el = fields[i];
        var error = validateField(el);
        showError(el, error);
        if (error && !firstInvalid) firstInvalid = el;
      }
      if (firstInvalid) {
        setStatus(msg("summary"));
        firstInvalid.focus();
        return;
      }

      var address = form.getAttribute("data-mailto") || "";
      if (!address) {
        /* No recipient was built in: say the e-mail could not be prepared and
         * point to the address on the page (not the "app should open" text). */
        setStatus(msg("no-address"));
        return;
      }
      var name = value("name");
      var email = value("email");
      var prefix = form.getAttribute("data-subject-prefix") || "";
      var fullSubject = prefix + ": " + (value("subject") || name);
      var body = value("message") + "\n\n— " + name + " <" + email + ">";
      var mailtoUrl = "mailto:" + encodeURIComponent(address).replace(/%40/g, "@") +
        "?subject=" + encodeURIComponent(fullSubject) +
        "&body=" + encodeURIComponent(body);

      if (mailtoUrl.length > MAX_MAILTO_LENGTH) {
        /* Too long for some mail apps: do not open a truncated message. */
        setStatus(msg("no-address"));
        return;
      }
      setStatus(msg("success"));
      window.location.href = mailtoUrl;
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
