// Copy buttons for the endpoint and every code block. Labels come from <html data-copy data-copied>.
(function () {
  var root = document.documentElement;
  var label = root.getAttribute("data-copy") || "Copy";
  var done = root.getAttribute("data-copied") || "Copied";

  function copy(text, button) {
    var finish = function () {
      button.textContent = done;
      setTimeout(function () { button.textContent = label; }, 2000);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(finish);
      return;
    }
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "absolute";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    document.body.removeChild(area);
    finish();
  }

  document.querySelectorAll(".code").forEach(function (block) {
    var pre = block.querySelector("pre");
    var button = document.createElement("button");
    button.type = "button";
    button.className = "copy";
    button.textContent = label;
    button.addEventListener("click", function () { copy(pre.innerText.replace(/\n$/, ""), button); });
    block.appendChild(button);
  });

  document.querySelectorAll("[data-copy-text]").forEach(function (button) {
    button.textContent = label;
    button.addEventListener("click", function () { copy(button.getAttribute("data-copy-text"), button); });
  });
})();
