// Dependency-free test of the exact fixture/search implementation embedded in index.html.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const html = fs.readFileSync(__dirname + "/index.html", "utf8");
const match = html.match(/<script>([\s\S]*?)let mode=/);
assert.ok(match, "fixture and lookup source present");
const cases = [["anti-heal","item-heal"],["trooper","concept-wave"],["mobility","item-move"],["Example marksman","hero-ranged"],["rotation threat","concept-pressure"],["notfound",null],["   ",null],["anti-heal rotation",null]];
const actual = vm.runInNewContext(match[1] + "\\nJSON.stringify(" + JSON.stringify(cases) + ".map(([q,id]) => [id,lookup(fixtures,q)[0]?.id??null]))");
for (const [expected, received] of JSON.parse(actual)) assert.equal(received, expected);
console.log(cases.length + "/" + cases.length + " lookup tests passed");
