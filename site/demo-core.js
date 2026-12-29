(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.mnlocDemo = api;
})(typeof globalThis === "undefined" ? this : globalThis, function () {
  "use strict";

  function readCatalog(text, label) {
    let value;
    try {
      value = JSON.parse(text);
    } catch (error) {
      return { error: `${label} is not valid JSON: ${error.message}` };
    }
    if (!value || Array.isArray(value) || typeof value !== "object") {
      return { error: `${label} must be a JSON object.` };
    }
    for (const [key, entry] of Object.entries(value)) {
      if (typeof entry !== "string") return { error: `${label} value for ${key} must be a string.` };
    }
    return { value };
  }

  function tokens(text) {
    return text.match(/(?<!\{)\{(?:[A-Za-z_][\w.-]*|\d+)\}(?!\})/g) || [];
  }

  function check(sourceText, translationText) {
    const source = readCatalog(sourceText, "Source");
    if (source.error) return { errors: [{ key: "", reason: source.error }] };
    const translation = readCatalog(translationText, "Translation");
    if (translation.error) return { errors: [{ key: "", reason: translation.error }] };
    const errors = [];
    for (const key of Object.keys(source.value)) {
      if (!Object.hasOwn(translation.value, key)) {
        errors.push({ key, reason: "translation key is missing" });
        continue;
      }
      const left = tokens(source.value[key]).sort();
      const right = tokens(translation.value[key]).sort();
      if (JSON.stringify(left) !== JSON.stringify(right)) {
        errors.push({ key, reason: "source and translation placeholders differ" });
      }
    }
    for (const key of Object.keys(translation.value)) {
      if (!Object.hasOwn(source.value, key)) errors.push({ key, reason: "key is not in source catalog" });
    }
    return { errors };
  }

  function correctedSample(translationText) {
    const parsed = readCatalog(translationText, "Translation");
    if (parsed.error) return { error: parsed.error };
    if (!Object.hasOwn(parsed.value, "welcome")) return { error: "The sample needs a welcome key." };
    parsed.value.welcome = "Тавтай морил, {name}!";
    return { text: JSON.stringify(parsed.value, null, 2) };
  }

  return { check, correctedSample };
});
