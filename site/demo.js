(function () {
  "use strict";

  const source = document.getElementById("source-data");
  const translation = document.getElementById("translation-data");
  const status = document.getElementById("demo-status");
  const list = document.getElementById("demo-findings");

  function render() {
    while (list.firstChild) list.removeChild(list.firstChild);
    const report = window.mnlocDemo.check(source.value, translation.value);
    if (report.errors.length === 0) {
      status.textContent = "PASS — no missing keys or simple brace placeholder mismatches found.";
      return;
    }
    status.textContent = `Review ${report.errors.length} finding${report.errors.length === 1 ? "" : "s"}.`;
    for (const item of report.errors) {
      const row = document.createElement("li");
      const key = item.key ? `${item.key}: ` : "";
      row.textContent = `${key}${item.reason}`;
      list.appendChild(row);
    }
  }

  document.getElementById("check-button").addEventListener("click", render);
  document.getElementById("fix-button").addEventListener("click", function () {
    const result = window.mnlocDemo.correctedSample(translation.value);
    if (result.error) {
      status.textContent = result.error;
      return;
    }
    translation.value = result.text;
    render();
  });
  render();
})();
