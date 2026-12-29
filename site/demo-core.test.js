const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const demo = require("./demo-core.js");

const examples = path.join(__dirname, "..", "examples");
const source = fs.readFileSync(path.join(examples, "source.json"), "utf8");
const broken = fs.readFileSync(path.join(examples, "broken-mn.json"), "utf8");
const clean = fs.readFileSync(path.join(examples, "mn.json"), "utf8");

test("matches the CLI broken fixture and finds the missing placeholder at the right key", () => {
  assert.deepEqual(demo.check(source, broken).errors, [
    { key: "welcome", reason: "source and translation placeholders differ" },
  ]);
});

test("one-click sample correction restores the placeholder", () => {
  const before = demo.check(source, broken);
  const corrected = demo.correctedSample(broken);
  assert.equal(before.errors[0].key, "welcome");
  assert.equal(demo.check(source, corrected.text).errors.length, 0);
  assert.equal(demo.check(source, clean).errors.length, 0);
});

test("flags missing and extra keys without modifying input", () => {
  const translation = JSON.stringify({ extra: "Нэмэлт" });
  const before = translation;
  assert.deepEqual(
    demo.check(JSON.stringify({ welcome: "Welcome, {name}!" }), translation).errors.map((row) => row.key),
    ["welcome", "extra"],
  );
  assert.equal(translation, before);
});

test("treats doubled braces as literals", () => {
  assert.equal(demo.check(JSON.stringify({ key: "Use {{name}}" }), JSON.stringify({ key: "Ашигла {{name}}" })).errors.length, 0);
});

