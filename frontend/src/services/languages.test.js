import { describe, expect, it } from "vitest";
import { formatLanguageName, languageName, PUBLIC_LANGUAGE_NAMES } from "./languages";

describe("formatLanguageName & languageName", () => {
  it("formats standard ISO language codes to full names", () => {
    expect(formatLanguageName("en")).toBe("English");
    expect(formatLanguageName("fr")).toBe("French");
    expect(formatLanguageName("hi")).toBe("Hindi");
    expect(formatLanguageName("ml")).toBe("Malayalam");
    expect(formatLanguageName("ta")).toBe("Tamil");
    expect(formatLanguageName("te")).toBe("Telugu");
    expect(formatLanguageName("kn")).toBe("Kannada");
    expect(formatLanguageName("ko")).toBe("Korean");
    expect(formatLanguageName("ja")).toBe("Japanese");
    expect(formatLanguageName("zh")).toBe("Chinese");
    expect(formatLanguageName("es")).toBe("Spanish");
    expect(formatLanguageName("de")).toBe("German");
    expect(formatLanguageName("it")).toBe("Italian");
    expect(formatLanguageName("pt")).toBe("Portuguese");
    expect(formatLanguageName("ru")).toBe("Russian");
    expect(formatLanguageName("ar")).toBe("Arabic");
    expect(formatLanguageName("tr")).toBe("Turkish");
    expect(formatLanguageName("th")).toBe("Thai");
    expect(formatLanguageName("id")).toBe("Indonesian");
  });

  it("handles uppercase and whitespace in codes", () => {
    expect(formatLanguageName("EN")).toBe("English");
    expect(formatLanguageName("  ML  ")).toBe("Malayalam");
    expect(formatLanguageName("KO")).toBe("Korean");
  });

  it("prioritizes storedName if provided", () => {
    expect(formatLanguageName("en", "British English")).toBe("British English");
    expect(formatLanguageName("ml", "Malayalam (India)")).toBe("Malayalam (India)");
  });

  it("falls back to Intl.DisplayNames for unmapped valid ISO codes", () => {
    expect(formatLanguageName("vi")).toBe("Vietnamese");
    expect(formatLanguageName("nl")).toBe("Dutch");
    expect(formatLanguageName("pl")).toBe("Polish");
  });

  it("handles empty or malformed codes gracefully", () => {
    expect(formatLanguageName("")).toBe("");
    expect(formatLanguageName(null)).toBe("");
    expect(formatLanguageName(undefined)).toBe("");
  });

  it("languageName aliases formatLanguageName identically", () => {
    expect(languageName("en")).toBe("English");
    expect(languageName("ml")).toBe("Malayalam");
    expect(languageName("ja")).toBe("Japanese");
  });
});
