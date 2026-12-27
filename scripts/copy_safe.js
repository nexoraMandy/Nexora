// COPY THAT ALWAYS COPIES (27/12/2026). Inside the browser of Telegram, X and others the clipboard is refused or does not
// exist: the button said COPIED and nothing had been copied, or the page raised an error. Every copy of the site goes through
// navigator.clipboard.writeText, so it is mended here once: the old way (a hidden text, selected) when the new one says no.
(function () {
  var old = function (t) {
    return new Promise(function (ok, no) {
      var a = document.createElement("textarea"), f = document.activeElement, d = 0;
      a.value = t; a.readOnly = true; a.style.cssText = "position:fixed;top:0;left:0;width:1px;height:1px;opacity:0;font-size:16px";
      (f && f.closest && f.closest("[role=dialog]") || document.body).appendChild(a);
      try { a.focus({ preventScroll: true }); a.select(); a.setSelectionRange(0, a.value.length); d = document.execCommand("copy"); } catch (e) {}
      a.remove();
      try { f && f.focus && f.focus({ preventScroll: true }); } catch (e) {}
      d ? ok() : no(new Error("copy refused"));
    });
  };
  try {
    var c = navigator.clipboard;
    if (c && c.writeText) { var w = c.writeText.bind(c); c.writeText = function (t) { try { return w(t).catch(function () { return old(t); }); } catch (e) { return old(t); } }; }
    else Object.defineProperty(navigator, "clipboard", { value: { writeText: old }, configurable: true });
  } catch (e) {}
})();
