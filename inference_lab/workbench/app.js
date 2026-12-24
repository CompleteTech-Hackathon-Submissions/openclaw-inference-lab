(function () {
  "use strict";
  var root = document.documentElement;
  var dark = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  var choice = "system";
  try {
    var saved = window.localStorage.getItem("ct-theme");
    if (saved === "light" || saved === "dark" || saved === "system") choice = saved;
  } catch (error) { /* storage unavailable: keep system */ }

  function apply() {
    root.setAttribute("data-theme", choice === "system" ? (dark && dark.matches ? "dark" : "light") : choice);
    document.querySelectorAll("[data-theme-choice]").forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.getAttribute("data-theme-choice") === choice));
    });
  }
  apply();
  if (dark && dark.addEventListener) dark.addEventListener("change", apply);

  function press(buttons, chosen) {
    buttons.forEach(function (button) { button.setAttribute("aria-pressed", String(button === chosen)); });
  }

  document.addEventListener("DOMContentLoaded", function () {
    apply();
    document.querySelectorAll(".js-only").forEach(function (node) { node.hidden = false; });
    var themes = document.querySelectorAll("[data-theme-choice]");
    themes.forEach(function (button) {
      button.addEventListener("click", function () {
        choice = button.getAttribute("data-theme-choice");
        try { window.localStorage.setItem("ct-theme", choice); } catch (error) { /* session only */ }
        apply();
      });
    });

    var panels = document.querySelectorAll(".comparison");
    var picks = document.querySelectorAll("[data-pick]");
    function pick(button) {
      var wanted = button.getAttribute("data-pick");
      panels.forEach(function (panel) { panel.hidden = wanted !== "all" && panel.id !== wanted; });
      press(picks, button);
    }
    picks.forEach(function (button) { button.addEventListener("click", function () { pick(button); }); });
    if (panels.length) {
      var latest = panels[panels.length - 1].id;
      picks.forEach(function (button) { if (button.getAttribute("data-pick") === latest) pick(button); });
    }

    var orders = document.querySelectorAll("[data-order-choice]");
    var pairs = document.getElementById("pairs");
    orders.forEach(function (button) {
      button.addEventListener("click", function () {
        pairs.setAttribute("data-order", button.getAttribute("data-order-choice"));
        press(orders, button);
      });
    });

    var metrics = document.querySelectorAll("[data-metric-choice]");
    metrics.forEach(function (button) {
      button.addEventListener("click", function () {
        var wanted = button.getAttribute("data-metric-choice");
        document.querySelectorAll("[data-metric]").forEach(function (figure) {
          figure.hidden = figure.getAttribute("data-metric") !== wanted;
        });
        press(metrics, button);
      });
    });
  });
}());
