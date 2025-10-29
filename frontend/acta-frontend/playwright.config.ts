import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  reporter: process.env.CI
    ? [["junit", { outputFile: "test-results/report.xml" }]]
    : [["list", { printSteps: true }]],
  webServer: {
    command: "pnpm run preview",
    port: 5173,
    reuseExistingServer: !process.env.CI,
    stdout: "ignore",
    stderr: "pipe",
  },
  use: {
    baseURL: "http://localhost:5173",
    trace: "on-first-retry",
  },
});
