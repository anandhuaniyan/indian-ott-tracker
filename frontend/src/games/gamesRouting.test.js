// @vitest-environment jsdom
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, it } from "vitest";

it("serves the Games catalogue instead of redirecting its artwork directory", () => {
  const nginx = readFileSync(resolve(process.cwd(), "nginx.conf"), "utf8");
  for (const route of ["/games", "/games/"]) {
    const start = nginx.indexOf(`location = ${route} {`);
    expect(start).toBeGreaterThan(-1);
    const block = nginx.slice(start, nginx.indexOf("\n  }", start));
    expect(block).toContain("if ($crawler_should_404) { return 404; }");
    expect(block).toContain("try_files /index.html =404;");
    expect(block).not.toContain("$uri/");
  }
});
